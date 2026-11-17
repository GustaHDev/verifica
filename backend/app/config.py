# app/config.py
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Aponta pro backend/.env, não importa de onde o comando foi executado
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_FILE, extra="ignore")

    # Obrigatórias: o servidor não sobe sem elas
    supabase_url: str
    supabase_secret_key: str

    # Opcionais por enquanto: viram obrigatórias quando o agente for ligado
    tavily_api_key: str | None = None
    fipe_api_token: str | None = None

    frontend_origin: str = "http://localhost:5173"


settings = Settings() # type: ignore