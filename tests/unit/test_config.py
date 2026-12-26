import pytest
from pydantic import ValidationError

from src.core.config import DEFAULT_JWT_SECRET_KEY, Settings


def test_default_jwt_secret_is_allowed_in_development() -> None:
    settings = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        JWT_SECRET_KEY=DEFAULT_JWT_SECRET_KEY,
    )

    assert settings.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY


def test_default_jwt_secret_is_rejected_outside_development() -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            JWT_SECRET_KEY=DEFAULT_JWT_SECRET_KEY,
        )


def test_own_jwt_secret_is_accepted_outside_development() -> None:
    settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        JWT_SECRET_KEY="una-clave-propia",
    )

    assert settings.ENVIRONMENT == "production"
