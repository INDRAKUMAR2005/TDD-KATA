import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DEV_DB = (
    "postgresql://event_booking_user:your_password@localhost:5432/event_booking"
)
DEFAULT_TEST_DB = (
    "postgresql://event_booking_user:your_password@localhost:5432/event_booking_test"
)


def _normalize_db_url(url: str) -> str:
    """Ensure SQLAlchemy uses the psycopg2 driver for PostgreSQL URLs."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg2://", 1)
    return url


class BaseConfig:
    """Shared Flask configuration defaults."""

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_size": 2, "max_overflow": 3}
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-insecure-key")
    CORS_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if origin.strip()
    ]


class DevConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(
        os.getenv("DATABASE_URL", DEFAULT_DEV_DB)
    )


class TestConfig(BaseConfig):
    """Test suite configuration using a dedicated test database or schema."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(
        os.getenv("TEST_DATABASE_URL", DEFAULT_TEST_DB)
    )
    TEST_DB_SCHEMA = os.getenv("TEST_DB_SCHEMA", "").strip()


class ProdConfig(BaseConfig):
    """Production configuration."""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(os.getenv("DATABASE_URL", ""))


CONFIG_BY_NAME: dict[str, type[BaseConfig]] = {
    "development": DevConfig,
    "testing": TestConfig,
    "production": ProdConfig,
}
