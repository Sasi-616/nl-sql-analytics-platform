# Deployment Guide

## Runtime

- Python 3.10 or newer
- MySQL 8.x
- Network access from the Streamlit host to MySQL
- Google Gemini API key

## Environment Variables

```text
GEMINI_API_KEY=...
APP_SECRET_KEY=...
AUTH_DB_PATH=data/app_metadata.db
QUERY_ROW_LIMIT=1000
```

For production, store these in your hosting platform's secret manager.

## Database User

Create a read-only analytics user for query execution.

```sql
CREATE USER 'analytics_reader'@'%' IDENTIFIED BY 'strong-password';
GRANT SELECT, SHOW VIEW ON your_database.* TO 'analytics_reader'@'%';
FLUSH PRIVILEGES;
```

The app validates SQL, but database permissions should still enforce read-only access.

## Local Deployment

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

## Sample Data

```bash
python -m database.load_sample_data --host localhost --port 3306 --username root --password your_mysql_password
```

## Streamlit Community Cloud

1. Push the project to GitHub.
2. Create a Streamlit app from the repository.
3. Add secrets from `.env.example`.
4. Make sure MySQL is reachable from Streamlit Cloud.
5. Use a managed MySQL service with TLS and IP allowlisting.

## Enterprise Deployment

- Run behind a reverse proxy with TLS.
- Use SSO or an enterprise identity provider for external access.
- Replace SQLite metadata with managed Postgres for horizontal scaling.
- Configure structured logs and query audit retention.
- Enforce network allowlists and MySQL TLS.
- Pin dependencies and scan the image in CI.
