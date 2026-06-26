import pytest
from fastapi import status


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "healthy"


def test_register_user(client):
    payload = {
        "email": "test@example.com",
        "password": "securepassword123",
        "first_name": "John",
        "last_name": "Doe",
        "roles": ["USER"]
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "hashed_password" not in data
    assert data["roles"] == ["USER"]


def test_register_duplicate_user(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "securepassword123",
        "first_name": "Jane",
        "last_name": "Doe"
    }
    # Register once
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    
    # Register again
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "already exists" in response.json()["detail"]


def test_login_user(client):
    # Register user
    email = "login@example.com"
    password = "securepassword123"
    register_payload = {
        "email": email,
        "password": password,
        "first_name": "Login",
        "last_name": "User"
    }
    client.post("/api/v1/auth/register", json=register_payload)
    
    # Login user
    login_payload = {
        "email": email,
        "password": password
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    
    # Check refresh token cookie is set
    assert "refresh_token" in response.cookies
    # Note: cookie check is simple, but we can verify it exists in response headers
    assert "refresh_token=" in response.headers.get("set-cookie")


def test_login_incorrect_credentials(client):
    # Try logging in with unregistered user
    login_payload = {
        "email": "notexists@example.com",
        "password": "somepassword"
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_jwks(client):
    response = client.get("/api/v1/auth/jwks")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "keys" in data
    assert len(data["keys"]) == 1
    key = data["keys"][0]
    assert key["kty"] == "RSA"
    assert key["alg"] == "RS256"
    assert key["use"] == "sig"
    assert "n" in key
    assert "e" in key


def test_refresh_token(client):
    # Register and login user to get refresh token cookie
    email = "refresh@example.com"
    password = "securepassword123"
    register_payload = {
        "email": email,
        "password": password
    }
    client.post("/api/v1/auth/register", json=register_payload)
    
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = client.post("/api/v1/auth/login", json=login_payload)
    assert login_response.status_code == status.HTTP_200_OK
    
    # Use refresh cookie to get new access token
    refresh_response = client.post("/api/v1/auth/refresh")
    assert refresh_response.status_code == status.HTTP_200_OK
    data = refresh_response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_logout(client):
    # Register and login
    email = "logout@example.com"
    password = "securepassword123"
    register_payload = {
        "email": email,
        "password": password
    }
    client.post("/api/v1/auth/register", json=register_payload)
    
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = client.post("/api/v1/auth/login", json=login_payload)
    assert "refresh_token" in login_response.cookies
    
    # Logout
    logout_response = client.post("/api/v1/auth/logout")
    assert logout_response.status_code == status.HTTP_200_OK
    # Refresh token cookie should be set to expire immediately (empty/deleted)
    assert "refresh_token=;" in logout_response.headers.get("set-cookie") or 'refresh_token=""' in logout_response.headers.get("set-cookie")
