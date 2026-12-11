from sqlalchemy import select

from app.extensions import db
from app.models.user import User


class UserRepository:
    """Database access operations for User records."""

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized email address."""
        stmt = select(User).where(User.email == email)
        return db.session.scalar(stmt)

    def get_by_id(self, user_id: int) -> User | None:
        """Fetch a user by primary key."""
        return db.session.get(User, user_id)

    def create(self, user: User) -> User:
        """Persist a new user record and flush to obtain its ID."""
        db.session.add(user)
        db.session.commit()
        return user

    def update(self, user: User) -> User:
        """Commit changes to an existing user record."""
        db.session.commit()
        return user
