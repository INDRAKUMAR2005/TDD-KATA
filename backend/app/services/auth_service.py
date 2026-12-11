from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from app.errors import DuplicateEmailError
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


class AuthService:
    """Authentication and registration business rules."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def register(self, name: str, email: str, password: str) -> tuple[User, str]:
        """Register a standard user with a unique email and return a JWT."""
        normalized_email = email.strip().lower()
        if self._users.get_by_email(normalized_email) is not None:
            raise DuplicateEmailError("An account with this email already exists.")

        user = User(
            name=name.strip(),
            email=normalized_email,
            password_hash=generate_password_hash(password),
            role=UserRole.USER.value,
        )
        created_user = self._users.create(user)
        token = create_access_token(
            identity=str(created_user.id),
            additional_claims={"role": created_user.role},
        )
        return created_user, token
