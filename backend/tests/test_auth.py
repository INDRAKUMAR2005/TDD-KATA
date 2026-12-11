from flask.testing import FlaskClient


def test_register_creates_user_and_returns_jwt(client: FlaskClient) -> None:
    payload = {
        "name": "Alice Tester",
        "email": "alice@example.com",
        "password": "strongpassword123",
    }

    response = client.post("/api/auth/register", json=payload)
    body = response.get_json()

    assert response.status_code == 201
    assert isinstance(body["access_token"], str)
    assert body["user"]["name"] == "Alice Tester"
    assert body["user"]["email"] == "alice@example.com"
    assert body["user"]["role"] == "user"
    assert "password_hash" not in body["user"]
    assert "password" not in body["user"]


def test_register_rejects_duplicate_email(client: FlaskClient) -> None:
    payload = {
        "name": "Alice Tester",
        "email": "alice@example.com",
        "password": "strongpassword123",
    }
    client.post("/api/auth/register", json=payload)

    duplicate_response = client.post("/api/auth/register", json=payload)
    body = duplicate_response.get_json()

    assert duplicate_response.status_code == 409
    assert body["error"]["code"] == "DUPLICATE_EMAIL"


def test_register_rejects_client_supplied_role(client: FlaskClient) -> None:
    payload = {
        "name": "Mallory Admin",
        "email": "mallory@example.com",
        "password": "strongpassword123",
        "role": "admin",
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_register_validates_required_fields(client: FlaskClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"name": "", "email": "not-an-email", "password": "123"},
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_login_returns_jwt_and_user_for_valid_credentials(
    client: FlaskClient,
) -> None:
    client.post(
        "/api/auth/register",
        json={
            "name": "Bob Tester",
            "email": "bob@example.com",
            "password": "strongpassword123",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "strongpassword123"},
    )
    body = response.get_json()

    assert response.status_code == 200
    assert isinstance(body["access_token"], str)
    assert body["user"]["email"] == "bob@example.com"
    assert body["user"]["role"] == "user"
    assert "password_hash" not in body["user"]


def test_login_rejects_wrong_password(client: FlaskClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "name": "Bob Tester",
            "email": "bob@example.com",
            "password": "strongpassword123",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "wrongpassword"},
    )

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_rejects_unknown_email(client: FlaskClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "strongpassword123"},
    )

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_validates_required_fields(client: FlaskClient) -> None:
    response = client.post("/api/auth/login", json={"email": "bad"})

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"
