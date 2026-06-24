# Architecture

## System Overview

The platform is a Streamlit SaaS-style analytics application that connects to MySQL, introspects schema metadata, uses Gemini to generate safe read-only SQL, executes validated queries, visualizes results, and stores user query history.

## Components

| Layer | Modules | Responsibility |
| --- | --- | --- |
| UI | `app.py`, `utils/styles.py` | Authentication screens, sidebar navigation, connection form, analytics workspace, schema browser, history, KPI cards, charts |
| Database Access | `database/connection.py`, `database/introspection.py` | MySQL SQLAlchemy engine creation, connection testing, database/table/column discovery |
| AI | `ai/gemini_client.py`, `ai/prompts.py` | Gemini API client and prompt templates for SQL, insights, and explanations |
| Services | `services/query_service.py`, `services/sql_validator.py`, `services/insight_service.py`, `services/dashboard_service.py` | SQL generation, SQL validation, query execution, business dashboard queries, insight generation |
| Metadata | `models/auth_store.py`, `models/history_store.py` | SQLite-backed users, password hashes, query audit history |
| Data Assets | `database/sample_schema.sql`, `database/load_sample_data.py` | Sample MySQL sales dataset and loader |

## Request Flow

1. User signs in or registers.
2. User connects to MySQL from the sidebar.
3. The app lists available databases and tables.
4. The selected database schema is introspected into a compact schema context.
5. User asks a business question.
6. Gemini receives the schema-aware prompt and returns SQL.
7. The SQL validator enforces:
   - Single statement only
   - `SELECT` or `WITH` only
   - Destructive and privileged keywords blocked
8. SQLAlchemy executes the query with a row limit fallback.
9. Pandas loads the result set.
10. Streamlit renders tables, CSV export, KPI cards, and Plotly charts.
11. Gemini can generate business insights and a query explanation.
12. Query history is written to local metadata storage.

## Security Controls

- Passwords are hashed with bcrypt.
- Sessions are managed with Streamlit session state.
- SQL is validated before execution.
- Non-read queries are blocked in application code.
- Production deployments should use a MySQL read-only user as a database-level backstop.
- Row limits prevent accidental large result extraction.
- Secrets are read from environment variables.

## Production Upgrade Path

- Replace SQLite metadata with managed Postgres for multi-instance deployments.
- Add enterprise SSO for centralized identity.
- Add role-based database access policies.
- Add structured logging and audit exports.
- Add async query execution for long-running warehouse queries.
- Add semantic metrics definitions for governed KPI generation.
