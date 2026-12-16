from sqlalchemy import create_engine, Column, Integer, String, JSON
from sqlalchemy.orm import sessionmaker, declarative_base
import bcrypt

DATABASE_URL = "sqlite:///./users.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    roles = Column(JSON)  # np. ["ROLE_ADMIN"] lub ["ROLE_USER"]


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db = SessionLocal()
if not db.query(User).filter(User.username == "admin").first():
    hashed_pw = bcrypt.hashpw(b"admin", bcrypt.gensalt()).decode("utf-8")
    admin = User(username="admin", hashed_password=hashed_pw, roles=["ROLE_ADMIN"])
    db.add(admin)
    db.commit()
db.close()
