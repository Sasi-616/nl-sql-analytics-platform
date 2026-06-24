import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    app_secret_key: str
    auth_db_path: str
    query_row_limit: int


def get_settings() -> Settings:
    auth_db_path = os.getenv("AUTH_DB_PATH", "data/app_metadata.db")
    Path(auth_db_path).parent.mkdir(parents=True, exist_ok=True)
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        app_secret_key=os.getenv("APP_SECRET_KEY", "dev-only-secret"),
        auth_db_path=auth_db_path,
        query_row_limit=int(os.getenv("QUERY_ROW_LIMIT", "1000")),
    )
