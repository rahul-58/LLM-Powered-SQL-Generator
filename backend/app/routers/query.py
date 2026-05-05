from fastapi import APIRouter, HTTPException

from app.schemas import (
    ExecuteSQLRequest,
    ExecuteSQLResponse,
    GenerateSQLRequest,
    GenerateSQLResponse,
    SchemaResponse,
)
from app.services.ollama_service import generate_sql
from app.services.schema_service import get_schema_description
from app.services.sql_service import execute_sql, validate_sql_is_read_only

router = APIRouter(prefix="/api", tags=["query"])


@router.get("/schema", response_model=SchemaResponse)
def read_schema() -> SchemaResponse:
    return SchemaResponse(schema=get_schema_description())


@router.post("/generate-sql", response_model=GenerateSQLResponse)
async def generate_sql_endpoint(payload: GenerateSQLRequest) -> GenerateSQLResponse:
    schema = get_schema_description()
    try:
        generated = await generate_sql(payload.question, schema)
        safe_sql = validate_sql_is_read_only(generated["sql"])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return GenerateSQLResponse(
        question=payload.question,
        sql=safe_sql,
        explanation=generated.get("explanation", ""),
        warnings=generated.get("warnings", []),
    )


@router.post("/execute", response_model=ExecuteSQLResponse)
def execute_sql_endpoint(payload: ExecuteSQLRequest) -> ExecuteSQLResponse:
    try:
        columns, rows = execute_sql(payload.sql)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ExecuteSQLResponse(
        sql=payload.sql,
        columns=columns,
        rows=rows,
        row_count=len(rows),
    )
