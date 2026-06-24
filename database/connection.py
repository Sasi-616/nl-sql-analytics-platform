from dataclasses import dataclass, replace
from urllib.parse import quote_plus

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


@dataclass(frozen=True)
class MySQLConnectionConfig:
    host: str
    port: int
    username: str
    password: str
    database: str | None = None

    def with_database(self, database: str) -> "MySQLConnectionConfig":
        return replace(self, database=database)


def build_mysql_url(config: MySQLConnectionConfig) -> str:
    password = quote_plus(config.password)
    db = f"/{config.database}" if config.database else ""
    return f"mysql+pymysql://{config.username}:{password}@{config.host}:{config.port}{db}?charset=utf8mb4"


def build_mysql_engine(config: MySQLConnectionConfig) -> Engine:
    return create_engine(build_mysql_url(config), pool_pre_ping=True, pool_recycle=1800)


def test_connection(config: MySQLConnectionConfig) -> tuple[bool, str]:
    try:
        engine = build_mysql_engine(config)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connected to MySQL."
    except Exception as exc:
        return False, str(exc)
