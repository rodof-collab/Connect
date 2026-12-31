import json
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = Field(default="", repr=False, exclude=True)
    database_url: str = Field(
        default="postgresql+psycopg://connect@127.0.0.1:55432/connect", repr=False
    )
    redis_url: str = Field(default="redis://127.0.0.1:56379/0", repr=False)
    log_level: str = "INFO"

    admin_ids: Annotated[list[Annotated[int, Field(strict=True, gt=0)]], NoDecode] = Field(
        default_factory=list
    )
    max_active_memberships: int | None = 10  # None = без лимита (BR-1, D-10)
    use_webhook: bool = False

    @field_validator("admin_ids", mode="before")
    @classmethod
    def split_admin_ids(cls, value: object) -> object:
        """ADMIN_IDS=123,456 из .env превращается в list[int]."""
        if isinstance(value, str):
            value = value.strip()
            if value.startswith("["):
                return json.loads(value)
            if not value:
                return []
            parts = [part.strip() for part in value.split(",")]
            if not all(part.isascii() and part.isdecimal() for part in parts):
                raise ValueError("ADMIN_IDS must contain decimal IDs")
            return [int(part) for part in parts]
        return value


settings = Settings()
