import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from ai.gemini_client import GeminiClient
from ai.prompts import EXPLAIN_PROMPT, SQL_GENERATION_PROMPT
from services.sql_validator import validate_select_only


def generate_sql_from_question(gemini: GeminiClient, question: str, schema_context: str) -> str:
    prompt = SQL_GENERATION_PROMPT.format(question=question, schema_context=schema_context)
    return validate_select_only(gemini.generate(prompt))


def execute_select_query(engine: Engine, sql: str, row_limit: int = 1000) -> pd.DataFrame:
    validated = validate_select_only(sql)
    limited_sql = validated
    if " limit " not in validated.lower():
        limited_sql = f"SELECT * FROM ({validated}) AS nl_sql_result LIMIT {row_limit}"
    with engine.connect() as conn:
        return pd.read_sql_query(text(limited_sql), conn)


def explain_sql(gemini: GeminiClient, sql: str, schema_context: str) -> str:
    validated = validate_select_only(sql)
    return gemini.generate(EXPLAIN_PROMPT.format(sql=validated, schema_context=schema_context))
