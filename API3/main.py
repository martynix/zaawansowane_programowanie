from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import jwt
import bcrypt

from users_db import User, get_db

app = FastAPI()

SECRET_KEY = "super_secret_key"
ALGORITHM = "HS256"

security = HTTPBearer()


class LoginData(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    password: str
    roles: list[str] = ["ROLE_USER"]


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def verify_admin(payload: dict = Depends(verify_token)):
    if "ROLE_ADMIN" not in payload.get("roles", []):
        raise HTTPException(status_code=403, detail="Admin role required")
    return payload


@app.post("/login")
def login(data: LoginData, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password = data.password.encode("utf-8")
    hashed_pw = user.hashed_password.encode("utf-8")

    if not bcrypt.checkpw(password, hashed_pw):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    payload = {
        "sub": user.username,
        "roles": user.roles,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}


@app.post("/users")
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(verify_admin),
):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="User already exists")

    hashed_pw = bcrypt.hashpw(data.password.encode("utf-8"), bcrypt.gensalt()).decode(
        "utf-8"
    )
    new_user = User(username=data.username, hashed_password=hashed_pw, roles=data.roles)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"id": new_user.id, "username": new_user.username, "roles": new_user.roles}


@app.get("/user_details")
def user_details(payload: dict = Depends(verify_token)):
    return {
        "username": payload.get("sub"),
        "roles": payload.get("roles"),
    }


# py -m pip install pyjwt
# py -m uvicorn main:app --reload
# http://127.0.0.1:8000/docs
