import re

import sqlparse


class SQLValidationError(ValueError):
    pass


BLOCKED_KEYWORDS = {
    "ALTER",
    "CREATE",
    "DELETE",
    "DROP",
    "INSERT",
    "MERGE",
    "REPLACE",
    "TRUNCATE",
    "UPDATE",
    "GRANT",
    "REVOKE",
    "CALL",
    "EXEC",
    "LOCK",
}


def clean_sql(sql: str) -> str:
    cleaned = sql.strip()
    cleaned = re.sub(r"^```(?:sql)?", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()
    cleaned = cleaned.strip("`").strip()
    return cleaned


def validate_select_only(sql: str) -> str:
    cleaned = clean_sql(sql)
    parsed = [stmt for stmt in sqlparse.parse(cleaned) if str(stmt).strip()]
    if len(parsed) != 1:
        raise SQLValidationError("Only one SQL statement is allowed.")

    statement = parsed[0]
    statement_type = statement.get_type().upper()
    if statement_type not in {"SELECT", "UNKNOWN"}:
        raise SQLValidationError("Only SELECT queries are allowed.")

    first_token = next((token.value.upper() for token in statement.tokens if not token.is_whitespace), "")
    if first_token not in {"SELECT", "WITH"}:
        raise SQLValidationError("Query must start with SELECT or WITH.")

    token_values = {token.value.upper() for token in statement.flatten() if not token.is_whitespace}
    blocked = token_values.intersection(BLOCKED_KEYWORDS)
    if blocked:
        raise SQLValidationError(f"Destructive or privileged keyword detected: {', '.join(sorted(blocked))}.")

    return cleaned.rstrip(";")
