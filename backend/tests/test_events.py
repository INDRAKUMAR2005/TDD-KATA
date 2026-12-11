from datetime import UTC, datetime, timedelta

from flask import Flask
from flask.testing import FlaskClient


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register_user_token(client: FlaskClient, email: str = "user@example.com") -> str:
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Regular User",
            "email": email,
            "password": "strongpassword123",
        },
    )
    return response.get_json()["access_token"]


def _create_admin_token(
    app: Flask, client: FlaskClient, email: str = "admin@example.com"
) -> str:
    runner = app.test_cli_runner()
    runner.invoke(
        args=[
            "create-admin",
            "--name",
            "Admin User",
            "--email",
            email,
            "--password",
            "adminpassword123",
        ]
    )
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "adminpassword123"},
    )
    return response.get_json()["access_token"]


def _future_iso(days: int = 7) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).isoformat()


def test_admin_can_create_event(app: Flask, client: FlaskClient) -> None:
    token = _create_admin_token(app, client)
    payload = {
        "code": "CONF-2026",
        "name": "PyConf India",
        "venue": "Bengaluru",
        "category": "conference",
        "starts_at": _future_iso(10),
        "ticket_price": "49.99",
        "seats_available": 100,
    }

    response = client.post("/api/events", json=payload, headers=_auth_headers(token))
    body = response.get_json()

    assert response.status_code == 201
    assert body["code"] == "CONF-2026"
    assert body["name"] == "PyConf India"
    assert body["category"] == "conference"
    assert body["ticket_price"] == "49.99"
    assert body["seats_available"] == 100
    assert "id" in body


def test_create_event_rejects_duplicate_code(app: Flask, client: FlaskClient) -> None:
    token = _create_admin_token(app, client)
    payload = {
        "code": "ROCK-01",
        "name": "Rock Night",
        "venue": "Mumbai",
        "category": "concert",
        "starts_at": _future_iso(5),
        "ticket_price": "25.00",
        "seats_available": 50,
    }
    client.post("/api/events", json=payload, headers=_auth_headers(token))

    duplicate = client.post("/api/events", json=payload, headers=_auth_headers(token))

    assert duplicate.status_code == 409
    assert duplicate.get_json()["error"]["code"] == "DUPLICATE_EVENT_CODE"


def test_create_event_requires_admin(app: Flask, client: FlaskClient) -> None:
    user_token = _register_user_token(client)
    payload = {
        "code": "SPORT-1",
        "name": "Derby",
        "venue": "Stadium",
        "category": "sports",
        "starts_at": _future_iso(3),
        "ticket_price": "15.00",
        "seats_available": 20,
    }

    unauth_resp = client.post("/api/events", json=payload)
    user_resp = client.post(
        "/api/events", json=payload, headers=_auth_headers(user_token)
    )

    assert unauth_resp.status_code == 401
    assert user_resp.status_code == 403


def test_create_event_validates_fields(app: Flask, client: FlaskClient) -> None:
    token = _create_admin_token(app, client)
    bad_payload = {
        "code": "BAD-1",
        "name": "Bad Event",
        "venue": "Hall",
        "category": "invalid_category",
        "starts_at": "not-a-date",
        "ticket_price": "-5.00",
        "seats_available": -1,
    }

    response = client.post(
        "/api/events", json=bad_payload, headers=_auth_headers(token)
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"
