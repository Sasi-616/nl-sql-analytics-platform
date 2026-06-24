import sqlite3
from pathlib import Path


class HistoryStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS query_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    question TEXT,
                    generated_sql TEXT NOT NULL,
                    execution_time_ms INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
                """
            )

    def add(self, user_id: int, question: str, generated_sql: str, execution_time_ms: int) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO query_history (user_id, question, generated_sql, execution_time_ms)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, question, generated_sql, execution_time_ms),
            )

    def list_for_user(self, user_id: int) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT question, generated_sql, execution_time_ms, created_at
                FROM query_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT 100
                """,
                (user_id,),
            ).fetchall()
        return [dict(row) for row in rows]
