import pytest
from fastapi.testclient import TestClient
import bcrypt

from main import app
from users_db import Base, engine, SessionLocal, User

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    admin_pw = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode("utf-8")
    user_pw = bcrypt.hashpw(b"user123", bcrypt.gensalt()).decode("utf-8")

    db.add(User(username="admin", hashed_password=admin_pw, roles=["ROLE_ADMIN"]))
    db.add(User(username="jan", hashed_password=user_pw, roles=["ROLE_USER"]))
    db.commit()
    db.close()


def test_login_success():
    response = client.post("/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid():
    response = client.post("/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401


def test_create_user_with_admin():
    login_res = client.post(
        "/login", json={"username": "admin", "password": "admin123"}
    )
    token = login_res.json()["access_token"]

    response = client.post(
        "/users",
        json={"username": "anna", "password": "anna123", "roles": ["ROLE_USER"]},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["username"] == "anna"


def test_create_user_without_admin():
    login_res = client.post("/login", json={"username": "jan", "password": "user123"})
    token = login_res.json()["access_token"]

    response = client.post(
        "/users",
        json={"username": "anna", "password": "anna123", "roles": ["ROLE_USER"]},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_user_details_authorized():
    login_res = client.post("/login", json={"username": "jan", "password": "user123"})
    token = login_res.json()["access_token"]

    response = client.get("/user_details", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["username"] == "jan"
    assert response.json()["roles"] == ["ROLE_USER"]


def test_user_details_no_token():
    response = client.get("/user_details")
    assert response.status_code == 403
