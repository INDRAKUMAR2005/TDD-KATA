import os

from flask import Blueprint, Flask, Response, jsonify

from app import models  # noqa: F401
from app.api.auth import auth_bp
from app.api.bookings import bookings_bp
from app.api.events import events_bp
from app.cli import register_cli_commands
from app.config import CONFIG_BY_NAME
from app.errors import register_error_handlers, register_jwt_error_handlers
from app.extensions import cors, db, jwt, migrate

health_bp = Blueprint("health", __name__)


@health_bp.get("/api/health")
def health_check() -> tuple[Response, int]:
    """Return service liveness status."""
    return jsonify({"status": "ok"}), 200


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    resolved_name = config_name or os.getenv("FLASK_ENV", "development")
    config_class = CONFIG_BY_NAME.get(resolved_name, CONFIG_BY_NAME["development"])

    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"])

    register_error_handlers(app)
    register_jwt_error_handlers(jwt)
    register_cli_commands(app)
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(bookings_bp)

    return app
