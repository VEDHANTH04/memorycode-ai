import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import settings

_lock = threading.Lock()


class StorageService:
    def __init__(self) -> None:
        database_path = Path(settings.database_path)
        if not database_path.is_absolute():
            database_path = Path(__file__).resolve().parents[1] / database_path
        database_path.parent.mkdir(parents=True, exist_ok=True)
        self.database_path = database_path
        self._lock = threading.Lock()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._lock, self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS reviews (
                    id TEXT PRIMARY KEY,
                    language TEXT NOT NULL,
                    project_name TEXT NOT NULL,
                    code TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS feedback (
                    id TEXT PRIMARY KEY,
                    review_id TEXT NOT NULL,
                    suggestion_id TEXT NOT NULL,
                    suggestion_title TEXT NOT NULL,
                    suggestion_description TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    feedback TEXT NOT NULL,
                    language TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (review_id) REFERENCES reviews(id)
                );
                CREATE TABLE IF NOT EXISTS demo_comparisons (
                    id TEXT PRIMARY KEY,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def save_review(self, review: dict[str, Any]) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                "INSERT INTO reviews (id, language, project_name, code, result_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    review["review_id"],
                    review["language"],
                    review["project_name"],
                    review.get("code", ""),
                    json.dumps(review, default=str),
                    review["created_at"],
                ),
            )

    def get_review(self, review_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT result_json FROM reviews WHERE id = ?", (review_id,)
            ).fetchone()
        return json.loads(row["result_json"]) if row else None

    def list_reviews(self, limit: int = 20, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        with self._connect() as connection:
            total = connection.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
            rows = connection.execute(
                "SELECT result_json FROM reviews ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [json.loads(row["result_json"]) for row in rows], int(total)

    def save_feedback(self, feedback: dict[str, Any]) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO feedback (
                    id, review_id, suggestion_id, suggestion_title, suggestion_description,
                    decision, feedback, language, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    feedback["feedback_id"],
                    feedback["review_id"],
                    feedback["suggestion_id"],
                    feedback["suggestion_title"],
                    feedback["suggestion_description"],
                    feedback["decision"],
                    feedback["feedback"],
                    feedback["language"],
                    feedback["created_at"],
                ),
            )

    def feedback_counts(self) -> tuple[int, int]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT decision, COUNT(*) AS count FROM feedback GROUP BY decision"
            ).fetchall()
        counts = {item["decision"]: item["count"] for item in row}
        return int(counts.get("accepted", 0)), int(counts.get("rejected", 0))

    def save_demo(self, comparison: dict[str, Any]) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                "INSERT INTO demo_comparisons (id, result_json, created_at) VALUES (?, ?, ?)",
                (
                    comparison["id"],
                    json.dumps(comparison, default=str),
                    comparison["created_at"],
                ),
            )

    def get_latest_demo(self) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT result_json FROM demo_comparisons ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
        return json.loads(row["result_json"]) if row else None

    @staticmethod
    def utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()


storage_service = StorageService()
