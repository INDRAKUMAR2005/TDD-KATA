from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash, generate_password_hash

from app.errors import DuplicateEmailError, InvalidCredentialsError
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

    def login(self, email: str, password: str) -> tuple[User, str]:
        """Authenticate a user by email and password and return a JWT."""
        normalized_email = email.strip().lower()
        user = self._users.get_by_email(normalized_email)
        if user is None or not check_password_hash(user.password_hash, password):
            raise InvalidCredentialsError("Invalid email or password.")

        token = create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role},
        )
        return user, token

    def create_admin(self, name: str, email: str, password: str) -> User:
        """Create an admin user account if the email is not already taken."""
        normalized_email = email.strip().lower()
        if self._users.get_by_email(normalized_email) is not None:
            raise DuplicateEmailError("An account with this email already exists.")

        admin = User(
            name=name.strip(),
            email=normalized_email,
            password_hash=generate_password_hash(password),
            role=UserRole.ADMIN.value,
        )
        return self._users.create(admin)
