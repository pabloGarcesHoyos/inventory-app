from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_JWT_SECRET_KEY = "change-this-secret-key"


class Settings(BaseSettings):
    APP_NAME: str = "Sistema de Gestión de Inventarios"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./inventory.db"
    JWT_SECRET_KEY: str = DEFAULT_JWT_SECRET_KEY
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @model_validator(mode="after")
    def validate_jwt_secret_key(self) -> "Settings":
        if (
            self.ENVIRONMENT != "development"
            and self.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
        ):
            raise ValueError(
                "JWT_SECRET_KEY debe cambiarse fuera del entorno de desarrollo"
            )
        return self


settings = Settings()
