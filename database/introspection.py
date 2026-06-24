from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


SYSTEM_DATABASES = {"information_schema", "mysql", "performance_schema", "sys"}


def get_databases(engine: Engine) -> list[str]:
    with engine.connect() as conn:
        rows = conn.execute(text("SHOW DATABASES")).fetchall()
    return [row[0] for row in rows if row[0] not in SYSTEM_DATABASES]


def get_tables(engine: Engine, database: str) -> list[str]:
    inspector = inspect(engine)
    return inspector.get_table_names(schema=database)


def get_schema_context(engine: Engine, database: str) -> str:
    inspector = inspect(engine)
    lines: list[str] = [f"Database: {database}", ""]
    for table in inspector.get_table_names(schema=database):
        lines.append(f"Table: {table}")
        for column in inspector.get_columns(table, schema=database):
            nullable = "NULL" if column.get("nullable") else "NOT NULL"
            lines.append(f"  - {column['name']} {column['type']} {nullable}")
        foreign_keys = inspector.get_foreign_keys(table, schema=database)
        for fk in foreign_keys:
            referred = f"{fk.get('referred_table')}({', '.join(fk.get('referred_columns') or [])})"
            constrained = ", ".join(fk.get("constrained_columns") or [])
            lines.append(f"  FK: {constrained} -> {referred}")
        lines.append("")
    return "\n".join(lines)
