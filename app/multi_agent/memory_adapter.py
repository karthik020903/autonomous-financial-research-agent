import json
import sqlite3
import uuid

from datetime import datetime, timezone
from pathlib import Path


class MultiAgentMemoryAdapter:

    def __init__(self, db_path="multi_agent_memory.db"):

        self.db_path = Path(db_path)

        self.initialize_database()

    def connect(self):

        return sqlite3.connect(
            self.db_path
        )

    def initialize_database(self):

        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS research_reports (
                    report_id TEXT PRIMARY KEY,
                    ticker TEXT NOT NULL,
                    research_question TEXT NOT NULL,
                    report_text TEXT NOT NULL,
                    evidence_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS research_episodes (
                    episode_id TEXT PRIMARY KEY,
                    report_id TEXT NOT NULL,
                    ticker TEXT NOT NULL,
                    execution_history TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(report_id)
                    REFERENCES research_reports(report_id)
                )
            """)

            connection.commit()

    def save(self, state):

        report_id = str(uuid.uuid4())

        episode_id = str(uuid.uuid4())

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        ticker = state.get(
            "ticker", "UNKNOWN"
        )

        query = state.get(
            "query", ""
        )

        report = state.get(
            "final_report", ""
        )

        evidence = state.get(
            "evidence_result", {}
        )

        history = state.get(
            "execution_history", []
        )

        with self.connect() as connection:

            connection.execute(
                """
                INSERT INTO research_reports (
                    report_id,
                    ticker,
                    research_question,
                    report_text,
                    evidence_json,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    report_id,
                    ticker,
                    query,
                    report,
                    json.dumps(evidence, default=str),
                    created_at
                )
            )

            connection.execute(
                """
                INSERT INTO research_episodes (
                    episode_id,
                    report_id,
                    ticker,
                    execution_history,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    episode_id,
                    report_id,
                    ticker,
                    json.dumps(history, default=str),
                    created_at
                )
            )

            connection.commit()

        return {
            "status": "saved",
            "report_id": report_id,
            "episode_id": episode_id,
            "database": str(self.db_path)
        }

    def get_report(self, report_id):

        with self.connect() as connection:

            row = connection.execute(
                """
                SELECT
                    report_id,
                    ticker,
                    research_question,
                    report_text,
                    evidence_json,
                    created_at
                FROM research_reports
                WHERE report_id = ?
                """,
                (report_id,)
            ).fetchone()

        if row is None:
            return None

        return {
            "report_id": row[0],
            "ticker": row[1],
            "research_question": row[2],
            "report_text": row[3],
            "evidence": json.loads(row[4]),
            "created_at": row[5]
        }

    def get_episode(self, episode_id):

        with self.connect() as connection:

            row = connection.execute(
                """
                SELECT
                    episode_id,
                    report_id,
                    ticker,
                    execution_history,
                    created_at
                FROM research_episodes
                WHERE episode_id = ?
                """,
                (episode_id,)
            ).fetchone()

        if row is None:
            return None

        return {
            "episode_id": row[0],
            "report_id": row[1],
            "ticker": row[2],
            "execution_history": json.loads(row[3]),
            "created_at": row[4]
        }

    def list_reports(self, limit=50):

        with self.connect() as connection:

            rows = connection.execute(
                """
                SELECT
                    report_id,
                    ticker,
                    research_question,
                    created_at
                FROM research_reports
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,)
            ).fetchall()

        return [
            {
                "report_id": row[0],
                "ticker": row[1],
                "research_question": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]