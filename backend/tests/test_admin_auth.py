from datetime import timedelta

from flask import Flask, jsonify
from flask.testing import FlaskClient
from flask_jwt_extended import create_access_token

from app import create_app
from app.api.auth import admin_required


def _make_admin_test_client() -> tuple[Flask, FlaskClient]:
    test_app = create_app("testing")

    @test_app.get("/api/test-admin")
    @admin_required
    def _admin_probe():
        return jsonify({"ok": True}), 200

    return test_app, test_app.test_client()


def test_create_admin_cli_creates_admin_user(app: Flask, client: FlaskClient) -> None:
    runner = app.test_cli_runner()
    result = runner.invoke(
        args=[
            "create-admin",
            "--name",
            "Site Admin",
            "--email",
            "admin@example.com",
            "--password",
            "adminpassword123",
        ]
    )

    assert result.exit_code == 0
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "adminpassword123"},
    )
    assert login_resp.status_code == 200
    assert login_resp.get_json()["user"]["role"] == "admin"


def test_create_admin_cli_rejects_duplicate_email(app: Flask) -> None:
    runner = app.test_cli_runner()
    args = [
        "create-admin",
        "--name",
        "Site Admin",
        "--email",
        "admin2@example.com",
        "--password",
        "adminpassword123",
    ]
    runner.invoke(args=args)

    second_result = runner.invoke(args=args)

    assert second_result.exit_code != 0


def test_admin_required_rejects_missing_and_invalid_tokens() -> None:
    _, probe_client = _make_admin_test_client()

    no_token = probe_client.get("/api/test-admin")
    bad_token = probe_client.get(
        "/api/test-admin",
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert no_token.status_code == 401
    assert bad_token.status_code == 401


def test_admin_required_rejects_expired_token() -> None:
    test_app, probe_client = _make_admin_test_client()
    with test_app.app_context():
        expired = create_access_token(
            identity="1",
            additional_claims={"role": "admin"},
            expires_delta=timedelta(seconds=-1),
        )

    response = probe_client.get(
        "/api/test-admin",
        headers={"Authorization": f"Bearer {expired}"},
    )

    assert response.status_code == 401


def test_admin_required_rejects_standard_user_with_403() -> None:
    test_app, probe_client = _make_admin_test_client()
    with test_app.app_context():
        user_token = create_access_token(
            identity="2",
            additional_claims={"role": "user"},
        )

    response = probe_client.get(
        "/api/test-admin",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "FORBIDDEN"


def test_admin_required_allows_admin_user() -> None:
    test_app, probe_client = _make_admin_test_client()
    with test_app.app_context():
        admin_token = create_access_token(
            identity="1",
            additional_claims={"role": "admin"},
        )

    response = probe_client.get(
        "/api/test-admin",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    assert response.get_json() == {"ok": True}
