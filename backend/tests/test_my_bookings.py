from datetime import UTC, datetime, timedelta

from flask import Flask
from flask.testing import FlaskClient


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register(client: FlaskClient, email: str) -> str:
    return client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "strongpassword123",
        },
    ).get_json()["access_token"]


def _admin_token(app: Flask, client: FlaskClient) -> str:
    app.test_cli_runner().invoke(
        args=[
            "create-admin",
            "--name",
            "Admin",
            "--email",
            "cadmin@example.com",
            "--password",
            "adminpassword123",
        ]
    )
    return client.post(
        "/api/auth/login",
        json={"email": "cadmin@example.com", "password": "adminpassword123"},
    ).get_json()["access_token"]


def _create_event(client: FlaskClient, admin_token: str, days: int = 5) -> dict:
    return client.post(
        "/api/events",
        json={
            "code": f"C-EV-{days}",
            "name": "Cancelable Concert",
            "venue": "Arena",
            "category": "concert",
            "starts_at": (datetime.now(UTC) + timedelta(days=days)).isoformat(),
            "ticket_price": "20.00",
            "seats_available": 10,
        },
        headers=_auth_headers(admin_token),
    ).get_json()


def test_my_bookings_and_cancel_restores_seats(app: Flask, client: FlaskClient) -> None:
    admin_token = _admin_token(app, client)
    owner_token = _register(client, "owner@example.com")
    other_token = _register(client, "other@example.com")
    event = _create_event(client, admin_token)

    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 4},
        headers=_auth_headers(owner_token),
    ).get_json()

    mine = client.get("/api/bookings/me", headers=_auth_headers(owner_token))
    assert mine.status_code == 200
    assert len(mine.get_json()["items"]) == 1

    # Non-owner cannot cancel
    forbidden = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=_auth_headers(other_token),
    )
    assert forbidden.status_code == 403

    # Owner cancels and seats are restored
    cancelled = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=_auth_headers(owner_token),
    )
    assert cancelled.status_code == 200
    assert cancelled.get_json()["status"] == "cancelled"
    assert cancelled.get_json()["cancelled_at"] is not None

    event_after = client.get(
        f"/api/events/{event['id']}", headers=_auth_headers(owner_token)
    ).get_json()
    assert event_after["seats_available"] == 10

    # Double cancel rejected with 409
    double_cancel = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=_auth_headers(owner_token),
    )
    assert double_cancel.status_code == 409
    assert double_cancel.get_json()["error"]["code"] == "BOOKING_ALREADY_CANCELLED"


def test_cancel_after_event_started_is_rejected(
    app: Flask, client: FlaskClient
) -> None:
    admin_token = _admin_token(app, client)
    user_token = _register(client, "late@example.com")
    event = _create_event(client, admin_token, days=5)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers=_auth_headers(user_token),
    ).get_json()

    # Move event start time into the past via admin update
    client.put(
        f"/api/events/{event['id']}",
        json={
            "code": event["code"],
            "name": event["name"],
            "venue": event["venue"],
            "category": event["category"],
            "starts_at": (datetime.now(UTC) - timedelta(hours=1)).isoformat(),
            "ticket_price": event["ticket_price"],
            "seats_available": 8,
        },
        headers=_auth_headers(admin_token),
    )

    resp = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=_auth_headers(user_token),
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "EVENT_ALREADY_STARTED"
