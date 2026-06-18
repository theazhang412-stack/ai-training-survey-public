from fastapi import HTTPException
import psycopg
from psycopg.rows import dict_row

from backend.app.schemas import InternshipHistoryRecord
from backend.app.settings import Settings


HISTORY_QUERY = """
SELECT id, raw_text, ai_result, created_at
FROM internship_history
ORDER BY created_at DESC;
"""


def get_internship_history(settings: Settings) -> list[InternshipHistoryRecord]:
    if not settings.database_url:
        raise HTTPException(
            status_code=503,
            detail="DATABASE_URL is not configured on the server.",
        )

    try:
        with psycopg.connect(settings.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(HISTORY_QUERY)
                rows = cursor.fetchall()
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to load internship history from PostgreSQL.",
        ) from exc

    return [InternshipHistoryRecord.model_validate(row) for row in rows]
