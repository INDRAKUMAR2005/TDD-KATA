from flask.testing import FlaskClient
from sqlalchemy import text

from app.extensions import db


def test_health_endpoint_returns_ok(client: FlaskClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_database_connection_is_alive() -> None:
    result = db.session.execute(text("SELECT 1")).scalar_one()

    assert result == 1
