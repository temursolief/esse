from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Essay Checker"
    environment: str = "development"
    frontend_origin: str = "http://localhost:3000"
    database_url: str = "sqlite+aiosqlite:///./essay_checker.db"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    qdrant_collection: str = "ielts_references"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
