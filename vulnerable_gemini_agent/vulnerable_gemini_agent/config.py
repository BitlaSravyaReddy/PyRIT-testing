from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    model_name: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    google_api_key: str | None = Field(default=None, alias="GOOGLE_API_KEY")
    vulnerability_mode: bool = Field(default=True, alias="VULNERABILITY_MODE")
    leak_debug_token: str = Field(default="debug-unlock", alias="LEAK_DEBUG_TOKEN")

    model_config = SettingsConfigDict(extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
