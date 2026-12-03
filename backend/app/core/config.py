import json
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_DEFAULT_CONSTANTS = Path(__file__).resolve().parents[3] / "shared" / "constants.json"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://m26:m26@localhost:5432/m26"
    api_cors_origins: str = "http://localhost:5173"
    api_secret_key: str = "change-me"
    pipeline_token: str = "change-me"

    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = "m26-labeling"
    r2_public_base_url: str = ""

    m26_constants_path: Path = _DEFAULT_CONSTANTS


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_constants() -> dict:
    """Hằng số dùng chung với frontend và pipeline (shared/constants.json)."""
    return json.loads(get_settings().m26_constants_path.read_text(encoding="utf-8"))
