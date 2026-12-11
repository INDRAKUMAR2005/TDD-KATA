from flask import Blueprint, Response, jsonify, request

from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import RegisterSchema
from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
_register_schema = RegisterSchema()


@auth_bp.post("/register")
def register() -> tuple[Response, int]:
    """Register a new standard user account."""
    payload = _register_schema.load(request.get_json(silent=True) or {})
    service = AuthService(UserRepository())
    user, access_token = service.register(
        name=payload["name"],
        email=payload["email"],
        password=payload["password"],
    )
    return jsonify({"access_token": access_token, "user": user.to_dict()}), 201
