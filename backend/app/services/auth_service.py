from flask_jwt_extended import create_access_token

from app.errors import DuplicateEmailError, InvalidCredentialsError
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.services.password_service import PasswordService


class AuthService:
    """Authentication and registration business rules."""

    def __init__(
        self,
        user_repository: UserRepository,
        password_service: PasswordService | None = None,
    ) -> None:
        self._users = user_repository
        self._passwords = password_service or PasswordService()

    def register(self, name: str, email: str, password: str) -> tuple[User, str]:
        """Register a standard user with a unique email and return a JWT."""
        created_user = self._create_user(
            name=name,
            email=email,
            password=password,
            role=UserRole.USER,
        )
        return created_user, self._issue_token(created_user)

    def login(self, email: str, password: str) -> tuple[User, str]:
        """Authenticate a user by email and password and return a JWT."""
        normalized_email = email.strip().lower()
        user = self._users.get_by_email(normalized_email)
        if user is None or not self._passwords.verify_password(
            user.password_hash, password
        ):
            raise InvalidCredentialsError("Invalid email or password.")

        return user, self._issue_token(user)

    def create_admin(self, name: str, email: str, password: str) -> User:
        """Create an admin user account if the email is not already taken."""
        return self._create_user(
            name=name,
            email=email,
            password=password,
            role=UserRole.ADMIN,
        )

    def _create_user(
        self, name: str, email: str, password: str, role: UserRole
    ) -> User:
        normalized_email = email.strip().lower()
        if self._users.get_by_email(normalized_email) is not None:
            raise DuplicateEmailError("An account with this email already exists.")

        user = User(
            name=name.strip(),
            email=normalized_email,
            password_hash=self._passwords.hash_password(password),
            role=role.value,
        )
        return self._users.create(user)

    def _issue_token(self, user: User) -> str:
        return create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role},
        )
