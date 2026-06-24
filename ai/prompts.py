SQL_GENERATION_PROMPT = """
You are a senior analytics engineer. Generate one MySQL SELECT query for the user's question.

Rules:
- Use only tables and columns present in the schema.
- Return SQL only, with no markdown fence and no explanation.
- The query must be read-only and start with SELECT or WITH.
- Prefer explicit joins and clear aliases.
- Add a LIMIT when the question does not imply a full aggregate result.
- Use MySQL syntax.

Schema:
{schema_context}

Question:
{question}
"""

INSIGHT_PROMPT = """
You are a senior data analyst. Convert the query result sample into business insights.
Return concise markdown with:
- Executive Summary
- Trends
- Anomalies
- Recommendations

Business question: {question}
SQL: {sql}
Result sample:
{sample}
"""

EXPLAIN_PROMPT = """
Explain this SQL query for a business user and data reviewer.
Cover:
- Tables used
- Joins used
- Filters applied
- Aggregations performed
- Output columns

Schema:
{schema_context}

SQL:
{sql}
"""
