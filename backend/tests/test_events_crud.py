from datetime import UTC, datetime, timedelta

from flask import Flask
from flask.testing import FlaskClient


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register_user_token(client: FlaskClient, email: str = "user2@example.com") -> str:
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
    app: Flask, client: FlaskClient, email: str = "admin2@example.com"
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


def _event_payload(code: str, days_offset: int) -> dict[str, object]:
    starts_at = (datetime.now(UTC) + timedelta(days=days_offset)).isoformat()
    return {
        "code": code,
        "name": f"Event {code}",
        "venue": "Main Arena",
        "category": "concert",
        "starts_at": starts_at,
        "ticket_price": "30.00",
        "seats_available": 50,
    }


def test_list_upcoming_events_requires_auth(client: FlaskClient) -> None:
    response = client.get("/api/events")

    assert response.status_code == 401


def test_list_upcoming_events_filters_past_and_paginates(
    app: Flask, client: FlaskClient
) -> None:
    admin_token = _create_admin_token(app, client)
    user_token = _register_user_token(client)
    client.post(
        "/api/events",
        json=_event_payload("PAST-1", -2),
        headers=_auth_headers(admin_token),
    )
    client.post(
        "/api/events",
        json=_event_payload("LATER-2", 10),
        headers=_auth_headers(admin_token),
    )
    client.post(
        "/api/events",
        json=_event_payload("SOON-1", 2),
        headers=_auth_headers(admin_token),
    )

    response = client.get(
        "/api/events?page=1&per_page=1", headers=_auth_headers(user_token)
    )
    body = response.get_json()

    assert response.status_code == 200
    assert body["total"] == 2
    assert body["pages"] == 2
    assert len(body["items"]) == 1
    assert body["items"][0]["code"] == "SOON-1"


def test_update_event_allows_own_code_and_rejects_conflict(
    app: Flask, client: FlaskClient
) -> None:
    admin_token = _create_admin_token(app, client)
    user_token = _register_user_token(client)
    first = client.post(
        "/api/events",
        json=_event_payload("EV-1", 4),
        headers=_auth_headers(admin_token),
    ).get_json()
    client.post(
        "/api/events",
        json=_event_payload("EV-2", 6),
        headers=_auth_headers(admin_token),
    )

    updated_payload = _event_payload("EV-1", 5)
    updated_payload["name"] = "Updated EV-1"
    ok_resp = client.put(
        f"/api/events/{first['id']}",
        json=updated_payload,
        headers=_auth_headers(admin_token),
    )
    assert ok_resp.status_code == 200
    assert ok_resp.get_json()["name"] == "Updated EV-1"

    conflict_payload = _event_payload("EV-2", 5)
    conflict_resp = client.put(
        f"/api/events/{first['id']}",
        json=conflict_payload,
        headers=_auth_headers(admin_token),
    )
    assert conflict_resp.status_code == 409
    assert conflict_resp.get_json()["error"]["code"] == "DUPLICATE_EVENT_CODE"

    forbidden_resp = client.put(
        f"/api/events/{first['id']}",
        json=updated_payload,
        headers=_auth_headers(user_token),
    )
    assert forbidden_resp.status_code == 403


def test_delete_event_works_for_admin_and_returns_404_when_missing(
    app: Flask, client: FlaskClient
) -> None:
    admin_token = _create_admin_token(app, client)
    user_token = _register_user_token(client)
    created = client.post(
        "/api/events",
        json=_event_payload("DEL-1", 4),
        headers=_auth_headers(admin_token),
    ).get_json()

    forbidden = client.delete(
        f"/api/events/{created['id']}", headers=_auth_headers(user_token)
    )
    assert forbidden.status_code == 403

    deleted = client.delete(
        f"/api/events/{created['id']}", headers=_auth_headers(admin_token)
    )
    assert deleted.status_code == 204

    missing = client.delete(
        f"/api/events/{created['id']}", headers=_auth_headers(admin_token)
    )
    assert missing.status_code == 404
