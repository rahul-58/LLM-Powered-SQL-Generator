from __future__ import annotations

import json

import httpx

from app.config import settings


SYSTEM_PROMPT = """
You are a careful SQL assistant.
Given a database schema and a user question, return valid SQLite SQL.
Rules:
1. Output JSON only.
2. Use only SELECT statements.
3. Do not modify data.
4. Prefer explicit column names.
5. Add ORDER BY when it helps readability.
6. If aggregation is needed, use meaningful aliases.
7. Keep the query compatible with SQLite.
8. Include a short plain-English explanation.
Return this JSON shape:
{
  "sql": "SELECT ...",
  "explanation": "...",
  "warnings": ["..."]
}
""".strip()


async def generate_sql(question: str, schema: str) -> dict:
    prompt = f"""
Database schema:
{schema}

User question:
{question}
""".strip()

    payload = {
        "model": settings.ollama_model,
        "system": SYSTEM_PROMPT,
        "prompt": prompt,
        "format": "json",
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(f"{settings.ollama_base_url}/api/generate", json=payload)
        response.raise_for_status()
        data = response.json()

    raw_response = data.get("response", "{}")
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model returned invalid JSON: {raw_response}") from exc

    if "sql" not in parsed:
        raise ValueError("Model response did not include SQL.")

    parsed.setdefault("explanation", "Generated from the schema and your question.")
    parsed.setdefault("warnings", [])
    return parsed
