from pathlib import Path
from typing import Self

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///data/app.db"
    jwt_secret: SecretStr = SecretStr("")
    debug_mode: bool = False
    use_reloader: bool = False
    port: int = 5000
    client_app_folder: Path = PROJECT_ROOT / "web"

    @model_validator(mode="after")
    def _validate_jwt_secret(self) -> Self:
        if not self.jwt_secret.get_secret_value():
            raise ValueError("JWT_SECRET must not be empty")
        return self


def load_settings() -> Settings:
    return Settings()
