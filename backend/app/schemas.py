from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    ollama_model: str


class GenerateSQLRequest(BaseModel):
    question: str = Field(..., min_length=3)


class GenerateSQLResponse(BaseModel):
    question: str
    sql: str
    explanation: str
    warnings: list[str] = []


class ExecuteSQLRequest(BaseModel):
    sql: str = Field(..., min_length=1)


class ExecuteSQLResponse(BaseModel):
    sql: str
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int


class SchemaResponse(BaseModel):
    schema: str
