from __future__ import annotations

from typing import Any

import sqlglot
from sqlalchemy import text

from app.config import settings
from app.database import get_connection


FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "CREATE",
    "REPLACE",
    "PRAGMA",
}


def validate_sql_is_read_only(sql: str) -> str:
    cleaned = sql.strip().rstrip(";")
    upper_sql = cleaned.upper()

    if any(keyword in upper_sql for keyword in FORBIDDEN_KEYWORDS):
        raise ValueError("Only read-only SELECT queries are allowed.")

    try:
        parsed = sqlglot.parse_one(cleaned, read="sqlite")
    except Exception as exc:
        raise ValueError(f"Generated SQL could not be parsed: {exc}") from exc

    if parsed.key != "select":
        raise ValueError("Only SELECT statements are allowed.")

    if "LIMIT" not in upper_sql:
        cleaned = f"{cleaned} LIMIT {settings.max_rows}"

    return cleaned


def execute_sql(sql: str) -> tuple[list[str], list[dict[str, Any]]]:
    safe_sql = validate_sql_is_read_only(sql)
    with get_connection() as connection:
        result = connection.execute(text(safe_sql))
        columns = list(result.keys())
        rows = [dict(row._mapping) for row in result.fetchall()]
    return columns, rows
