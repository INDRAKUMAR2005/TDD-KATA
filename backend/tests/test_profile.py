from flask.testing import FlaskClient


def test_get_and_update_profile_persists_phone_and_location(
    client: FlaskClient,
) -> None:
    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Indrakumar M",
            "email": "profile@example.com",
            "password": "strongpassword123",
        },
    ).get_json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    updated = client.put(
        "/api/auth/me",
        json={
            "name": "Indrakumar M",
            "phone": "+91 9876543210",
            "location": "Chennai, India",
        },
        headers=headers,
    )
    body = updated.get_json()

    assert updated.status_code == 200
    assert body["phone"] == "+91 9876543210"
    assert body["location"] == "Chennai, India"
    assert body["email"] == "profile@example.com"

    fetched = client.get("/api/auth/me", headers=headers).get_json()
    assert fetched["phone"] == "+91 9876543210"
    assert fetched["location"] == "Chennai, India"
