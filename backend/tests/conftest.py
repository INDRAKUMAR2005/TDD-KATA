from collections.abc import Generator

import pytest
from flask import Flask
from flask.testing import FlaskClient
from sqlalchemy import event, text

from app import create_app
from app.extensions import db


def _configure_test_schema(schema_name: str) -> None:
    """Create the isolated test schema and set search_path on every connection."""
    if not schema_name:
        return

    with db.engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}"'))

    @event.listens_for(db.engine, "checkout")
    def _set_search_path(
        dbapi_connection, _connection_record, _connection_proxy
    ) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute(f'SET search_path TO "{schema_name}"')
        cursor.close()

    # Ensure already-pooled connections also use the test schema.
    db.engine.dispose()


@pytest.fixture(scope="session")
def app() -> Generator[Flask, None, None]:
    """Create the Flask application and database schema for the test session."""
    flask_app = create_app("testing")
    schema_name = flask_app.config.get("TEST_DB_SCHEMA", "")

    with flask_app.app_context():
        _configure_test_schema(schema_name)
        db.drop_all()
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app: Flask) -> FlaskClient:
    """Provide a Flask test client."""
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_database(app: Flask) -> Generator[None, None, None]:
    """Isolate each test by truncating all tables afterward."""
    yield

    db.session.remove()
    schema_name = app.config.get("TEST_DB_SCHEMA", "")
    prefix = f'"{schema_name}".' if schema_name else ""
    table_names = [table.name for table in reversed(db.metadata.sorted_tables)]
    if table_names:
        joined = ", ".join(f'{prefix}"{name}"' for name in table_names)
        with db.engine.begin() as connection:
            connection.execute(
                text(f"TRUNCATE TABLE {joined} RESTART IDENTITY CASCADE")
            )
