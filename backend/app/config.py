from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_FILE, extra="ignore")

    supabase_url: str
    supabase_secret_key: str
    supabase_publishable_key: str | None = None

    google_api_key: str | None = None
    tavily_api_key: str | None = None
    fipe_api_token: str | None = None

    frontend_origin: str = "http://localhost:5173"


settings = Settings()  # type: ignore[call-arg]
