from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import DateTime, Integer, String

from app.extensions import db


class UserRole(StrEnum):
    """Supported user roles in the system."""

    USER = "user"
    ADMIN = "admin"


class User(db.Model):
    """Registered user account."""

    __tablename__ = "users"

    id = db.Column(Integer, primary_key=True)
    name = db.Column(String(120), nullable=False)
    email = db.Column(String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(String(255), nullable=False)
    role = db.Column(String(20), nullable=False, default=UserRole.USER.value)
    phone = db.Column(String(32), nullable=True)
    location = db.Column(String(120), nullable=True)
    created_at = db.Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )

    def to_dict(self) -> dict[str, int | str | None]:
        """Serialize public user attributes without sensitive credentials."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "phone": self.phone,
            "location": self.location,
            "created_at": self.created_at.isoformat(),
        }
