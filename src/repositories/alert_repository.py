from __future__ import annotations

from typing import Any

import pandas as pd

from database.db import get_connection
from models.entities import AlertEvent


class AlertRepository:
    def save(self, alert: AlertEvent, sent_to_aws: bool) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO alerts (
                    event_type, severity, message, recommendation,
                    source_module, event_time, sent_to_aws
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    alert.event_type,
                    alert.severity,
                    alert.message,
                    alert.recommendation,
                    alert.source_module,
                    alert.event_time.isoformat(timespec="seconds"),
                    int(sent_to_aws),
                ),
            )

    def list_recent(self, limit: int = 50) -> pd.DataFrame:
        with get_connection() as conn:
            query = """
            SELECT
                id,
                event_time,
                event_type,
                severity,
                source_module,
                message,
                recommendation,
                sent_to_aws,
                created_at
            FROM alerts
            ORDER BY event_time DESC
            LIMIT ?
            """
            return pd.read_sql_query(query, conn, params=(limit,))

    def count_by_severity(self) -> dict[str, int]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT severity, COUNT(*) AS total
                FROM alerts
                GROUP BY severity
                """
            ).fetchall()
        return {str(row["severity"]): int(row["total"]) for row in rows}
