"""
Unit & Integration Tests for Authentication System (Signup, Login, Protected Endpoints)
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.models.database import Base, engine, SessionLocal
from backend.app.services.auth_service import AuthService

@pytest.fixture(scope="module", autouse=True)
def init_auth_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        AuthService.seed_default_user_if_missing(db)
    finally:
        db.close()

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_default_researcher_login(client):
    res = client.post("/api/v1/auth/login", json={
        "email": "researcher@cafe-mh.gov.in",
        "password": "Research@2026"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["email"] == "researcher@cafe-mh.gov.in"
    assert data["token_type"] == "bearer"

def test_login_wrong_password(client):
    res = client.post("/api/v1/auth/login", json={
        "email": "researcher@cafe-mh.gov.in",
        "password": "IncorrectPassword123"
    })
    assert res.status_code == 401
    assert "detail" in res.json()

def test_new_user_signup_and_login(client):
    import time
    email = f"rajesh.patil.{int(time.time()*1000)}@punecollege.ac.in"
    password = "SecurePassword@2026"
    
    # 1. Sign up
    signup_res = client.post("/api/v1/auth/signup", json={
        "full_name": "Dr. Rajesh Patil",
        "email": email,
        "password": password,
        "role": "researcher"
    })
    assert signup_res.status_code == 200
    signup_data = signup_res.json()
    assert signup_data["email"] == email
    assert "access_token" in signup_data
    token = signup_data["access_token"]

    # 2. Access /auth/me with bearer token
    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["full_name"] == "Dr. Rajesh Patil"
    assert me_data["email"] == email

    # 3. Log in with newly registered credentials
    login_res = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": password
    })
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

def test_duplicate_email_signup_rejected(client):
    import time
    email = f"duplicate.{int(time.time()*1000)}@cafe-mh.gov.in"
    password = "MyPassword@123"

    # First registration
    first_res = client.post("/api/v1/auth/signup", json={
        "full_name": "First User",
        "email": email,
        "password": password,
        "role": "researcher"
    })
    assert first_res.status_code == 200

    # Duplicate registration should return 400
    dup_res = client.post("/api/v1/auth/signup", json={
        "full_name": "Second User",
        "email": email,
        "password": password,
        "role": "researcher"
    })
    assert dup_res.status_code == 400
    assert "already exists" in dup_res.json()["detail"].lower()

def test_auth_me_unauthorized_without_token(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
