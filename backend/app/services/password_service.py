from werkzeug.security import check_password_hash, generate_password_hash


class PasswordService:
    """Encapsulates password hashing and constant-time verification."""

    def hash_password(self, plain_password: str) -> str:
        """Hash a plaintext password using Werkzeug's salted PBKDF2/scrypt."""
        return generate_password_hash(plain_password)

    def verify_password(self, password_hash: str, plain_password: str) -> bool:
        """Verify a plaintext password against its stored hash."""
        return check_password_hash(password_hash, plain_password)
