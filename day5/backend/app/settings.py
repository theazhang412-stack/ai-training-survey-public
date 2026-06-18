import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


class Settings:
    openai_api_key: str | None
    openai_base_url: str | None
    openai_api_mode: str
    openai_model: str
    database_url: str | None
    allowed_origins: list[str]
    frontend_dir: Path

    def __init__(self) -> None:
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_base_url = os.getenv("OPENAI_BASE_URL") or None
        self.openai_api_mode = os.getenv("OPENAI_API_MODE", "auto").lower()
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.database_url = os.getenv("DATABASE_URL") or None
        origins = os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:8000,http://127.0.0.1:8000",
        )
        self.allowed_origins = [origin.strip() for origin in origins.split(",") if origin.strip()]
        self.frontend_dir = ROOT_DIR / "frontend" / "src"


@lru_cache
def get_settings() -> Settings:
    return Settings()
