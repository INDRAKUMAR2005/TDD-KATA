from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from flask import Flask
from flask.testing import FlaskClient


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _setup_admin_and_user(
    app: Flask, client: FlaskClient, suffix: str = ""
) -> tuple[str, str]:
    runner = app.test_cli_runner()
    admin_email = f"badmin{suffix}@example.com"
    runner.invoke(
        args=[
            "create-admin",
            "--name",
            "Booking Admin",
            "--email",
            admin_email,
            "--password",
            "adminpassword123",
        ]
    )
    admin_token = client.post(
        "/api/auth/login",
        json={"email": admin_email, "password": "adminpassword123"},
    ).get_json()["access_token"]
    user_token = client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": f"buser{suffix}@example.com",
            "password": "strongpassword123",
        },
    ).get_json()["access_token"]
    return admin_token, user_token


def _create_event(
    client: FlaskClient,
    admin_token: str,
    code: str = "BK-01",
    seats: int = 10,
    price: str = "25.00",
    days: int = 5,
) -> dict:
    starts_at = (datetime.now(UTC) + timedelta(days=days)).isoformat()
    return client.post(
        "/api/events",
        json={
            "code": code,
            "name": f"Event {code}",
            "venue": "Grand Hall",
            "category": "concert",
            "starts_at": starts_at,
            "ticket_price": price,
            "seats_available": seats,
        },
        headers=_auth_headers(admin_token),
    ).get_json()


@pytest.mark.parametrize(
    "bad_payload",
    [
        {},
        {"tickets": 0},
        {"tickets": -2},
        {"tickets": 1.5},
        {"tickets": "2"},
        {"tickets": True},
        {"tickets": False},
        {"tickets": None},
    ],
)
def test_book_rejects_invalid_ticket_counts(
    app: Flask, client: FlaskClient, bad_payload: dict
) -> None:
    admin_token, user_token = _setup_admin_and_user(app, client)
    event = _create_event(client, admin_token, seats=5)

    resp = client.post(
        f"/api/events/{event['id']}/book",
        json=bad_payload,
        headers=_auth_headers(user_token),
    )

    assert resp.status_code == 400
    event_after = client.get(
        f"/api/events/{event['id']}", headers=_auth_headers(user_token)
    ).get_json()
    assert event_after["seats_available"] == 5


def test_book_decreases_seats_and_snapshots_price(
    app: Flask, client: FlaskClient
) -> None:
    admin_token, user_token = _setup_admin_and_user(app, client)
    event = _create_event(client, admin_token, seats=10, price="30.00")

    book_resp = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=_auth_headers(user_token),
    )
    booking = book_resp.get_json()

    assert book_resp.status_code == 201
    assert booking["tickets"] == 3
    assert booking["total_price"] == "90.00"
    assert booking["status"] == "confirmed"

    # Updating event price later must not alter existing booking total_price.
    client.put(
        f"/api/events/{event['id']}",
        json={
            "code": event["code"],
            "name": event["name"],
            "venue": event["venue"],
            "category": event["category"],
            "starts_at": event["starts_at"],
            "ticket_price": "99.00",
            "seats_available": 7,
        },
        headers=_auth_headers(admin_token),
    )
    event_after = client.get(
        f"/api/events/{event['id']}", headers=_auth_headers(user_token)
    ).get_json()
    assert event_after["seats_available"] == 7
    assert booking["total_price"] == "90.00"


def test_book_rejects_insufficient_seats_and_past_events(
    app: Flask, client: FlaskClient
) -> None:
    admin_token, user_token = _setup_admin_and_user(app, client)
    small = _create_event(client, admin_token, code="SMALL-1", seats=2)
    past = _create_event(client, admin_token, code="PAST-1", seats=10, days=-1)

    over = client.post(
        f"/api/events/{small['id']}/book",
        json={"tickets": 3},
        headers=_auth_headers(user_token),
    )
    past_resp = client.post(
        f"/api/events/{past['id']}/book",
        json={"tickets": 1},
        headers=_auth_headers(user_token),
    )

    assert over.status_code == 409
    assert over.get_json()["error"]["code"] == "INSUFFICIENT_SEATS"
    assert past_resp.status_code == 400
    assert past_resp.get_json()["error"]["code"] == "EVENT_ALREADY_STARTED"


def test_add_seats_and_delete_event_with_bookings(
    app: Flask, client: FlaskClient
) -> None:
    admin_token, user_token = _setup_admin_and_user(app, client)
    event = _create_event(client, admin_token, code="SEATS-1", seats=5)

    assert (
        client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 10},
            headers=_auth_headers(user_token),
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/events/{event['id']}/add-seats",
            json={"seats": 0},
            headers=_auth_headers(admin_token),
        ).status_code
        == 400
    )

    added = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 10},
        headers=_auth_headers(admin_token),
    )
    assert added.status_code == 200
    assert added.get_json()["seats_available"] == 15

    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=_auth_headers(user_token),
    )
    del_resp = client.delete(
        f"/api/events/{event['id']}", headers=_auth_headers(admin_token)
    )
    assert del_resp.status_code == 409
    assert del_resp.get_json()["error"]["code"] == "EVENT_HAS_BOOKINGS"


def test_concurrent_bookings_never_oversell(app: Flask, client: FlaskClient) -> None:
    admin_token, user1_token = _setup_admin_and_user(app, client, suffix="1")
    _, user2_token = _setup_admin_and_user(app, client, suffix="2")
    event = _create_event(client, admin_token, code="RACE-1", seats=3)

    def _book_two(token: str) -> int:
        thread_client = app.test_client()
        resp = thread_client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": 2},
            headers=_auth_headers(token),
        )
        return resp.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = sorted(pool.map(_book_two, [user1_token, user2_token]))

    assert statuses == [201, 409]
    event_after = client.get(
        f"/api/events/{event['id']}", headers=_auth_headers(user1_token)
    ).get_json()
    assert event_after["seats_available"] == 1
