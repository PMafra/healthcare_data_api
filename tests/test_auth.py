def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "password" not in data


def test_register_duplicate_email(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )

    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "anotherpassword"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={"email": "invalid-email", "password": "testpassword123"},
    )
    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "short"},
    )
    assert response.status_code == 422


def test_login_success(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )

    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )

    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_nonexistent_user(client):
    response = client.post(
        "/auth/token",
        data={"username": "nonexistent@example.com", "password": "testpassword123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_access_protected_endpoint_without_token(client):
    response = client.get("/patients")
    assert response.status_code == 401


def test_access_protected_endpoint_with_invalid_token(client):
    response = client.get("/patients", headers={"Authorization": "Bearer invalid_token"})
    assert response.status_code == 401


def test_get_current_user(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    login_response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    token = login_response.json()["access_token"]

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "password" not in data


def test_get_current_user_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_refresh_token(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    login_response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_refresh_token_with_invalid_token(client):
    response = client.post(
        "/auth/refresh",
        json={"refresh_token": "invalid_token"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid refresh token"


def test_refresh_token_with_access_token(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    login_response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    access_token = login_response.json()["access_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": access_token},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid refresh token"


def test_logout(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    login_response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    token = login_response.json()["access_token"]

    response = client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 204


def test_logout_without_token(client):
    response = client.post("/auth/logout")
    assert response.status_code == 401


def test_login_returns_refresh_token(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "testpassword123"},
    )

    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpassword123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["access_token"] != data["refresh_token"]
