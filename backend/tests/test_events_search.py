from datetime import UTC, datetime, timedelta

from flask import Flask
from flask.testing import FlaskClient


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _seed_events(app: Flask, client: FlaskClient) -> str:
    runner = app.test_cli_runner()
    runner.invoke(
        args=[
            "create-admin",
            "--name",
            "Search Admin",
            "--email",
            "searchadmin@example.com",
            "--password",
            "adminpassword123",
        ]
    )
    admin_token = client.post(
        "/api/auth/login",
        json={"email": "searchadmin@example.com", "password": "adminpassword123"},
    ).get_json()["access_token"]

    base = datetime.now(UTC)
    events = [
        {
            "code": "S-CONCERT",
            "name": "Indie Rock Night",
            "venue": "Blue Note Club",
            "category": "concert",
            "starts_at": (base + timedelta(days=2)).isoformat(),
            "ticket_price": "40.00",
            "seats_available": 100,
        },
        {
            "code": "S-CONF",
            "name": "Python Summit",
            "venue": "Convention Center",
            "category": "conference",
            "starts_at": (base + timedelta(days=5)).isoformat(),
            "ticket_price": "120.00",
            "seats_available": 200,
        },
        {
            "code": "S-SPORTS",
            "name": "City Derby",
            "venue": "National Stadium",
            "category": "sports",
            "starts_at": (base + timedelta(days=10)).isoformat(),
            "ticket_price": "25.00",
            "seats_available": 50,
        },
        {
            "code": "S-PAST",
            "name": "Old Rock Show",
            "venue": "Blue Note Club",
            "category": "concert",
            "starts_at": (base - timedelta(days=3)).isoformat(),
            "ticket_price": "15.00",
            "seats_available": 10,
        },
    ]
    for event in events:
        client.post("/api/events", json=event, headers=_auth_headers(admin_token))

    user_token = client.post(
        "/api/auth/register",
        json={
            "name": "Search User",
            "email": "searchuser@example.com",
            "password": "strongpassword123",
        },
    ).get_json()["access_token"]
    return user_token


def test_search_by_name_and_venue_case_insensitive(
    app: Flask, client: FlaskClient
) -> None:
    token = _seed_events(app, client)

    by_name = client.get("/api/events/search?name=rock", headers=_auth_headers(token))
    by_venue = client.get(
        "/api/events/search?venue=convention", headers=_auth_headers(token)
    )

    assert by_name.status_code == 200
    assert [e["code"] for e in by_name.get_json()["items"]] == ["S-CONCERT"]
    assert [e["code"] for e in by_venue.get_json()["items"]] == ["S-CONF"]


def test_search_by_category_and_price_range(app: Flask, client: FlaskClient) -> None:
    token = _seed_events(app, client)

    by_cat = client.get(
        "/api/events/search?category=sports", headers=_auth_headers(token)
    )
    by_price = client.get(
        "/api/events/search?min_price=30&max_price=100",
        headers=_auth_headers(token),
    )

    assert [e["code"] for e in by_cat.get_json()["items"]] == ["S-SPORTS"]
    assert [e["code"] for e in by_price.get_json()["items"]] == ["S-CONCERT"]


def test_search_by_date_range_and_combined_filters(
    app: Flask, client: FlaskClient
) -> None:
    token = _seed_events(app, client)
    now = datetime.now(UTC)
    date_from = (now + timedelta(days=3)).date().isoformat()
    date_to = (now + timedelta(days=7)).date().isoformat()

    by_dates = client.get(
        f"/api/events/search?date_from={date_from}&date_to={date_to}",
        headers=_auth_headers(token),
    )
    combined = client.get(
        "/api/events/search?name=rock&category=concert&min_price=20&max_price=50",
        headers=_auth_headers(token),
    )

    assert [e["code"] for e in by_dates.get_json()["items"]] == ["S-CONF"]
    assert [e["code"] for e in combined.get_json()["items"]] == ["S-CONCERT"]
