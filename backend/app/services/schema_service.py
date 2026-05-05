from sqlalchemy import inspect

from app.database import engine


def get_schema_description() -> str:
    inspector = inspect(engine)
    lines: list[str] = []

    for table_name in inspector.get_table_names():
        lines.append(f"Table: {table_name}")
        for column in inspector.get_columns(table_name):
            col_type = str(column['type'])
            nullable = "NULL" if column.get("nullable", True) else "NOT NULL"
            lines.append(f"  - {column['name']} ({col_type}, {nullable})")

        foreign_keys = inspector.get_foreign_keys(table_name)
        for fk in foreign_keys:
            referred_table = fk.get("referred_table")
            constrained = ", ".join(fk.get("constrained_columns", []))
            referred = ", ".join(fk.get("referred_columns", []))
            lines.append(f"  - FK: {constrained} -> {referred_table}({referred})")

        lines.append("")

    return "\n".join(lines).strip()
