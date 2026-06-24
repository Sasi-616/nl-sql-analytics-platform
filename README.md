# Natural Language to SQL Analytics Platform

Production-ready Streamlit application for secure, schema-aware analytics over MySQL using Google Gemini.

## Architecture

- **Frontend:** Streamlit enterprise dashboard with sidebar navigation, authentication, schema browser, query workspace, KPI cards, Plotly charts, and CSV export.
- **Backend:** Python services using SQLAlchemy, PyMySQL, Pandas, and SQLite metadata storage.
- **AI Layer:** Google Gemini prompt pipeline for SQL generation, business insights, and query explanation.
- **Security:** Registration/login, session state, bcrypt password hashing, read-only SQL validation, single-statement enforcement, destructive keyword blocking, and row limits.
- **Data:** MySQL business schema with customers, products, orders, and order items.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full component design and request flow.

## Folder Structure

```text
project/
├── app.py
├── ai/
│   ├── gemini_client.py
│   └── prompts.py
├── assets/
├── data/
├── database/
│   ├── connection.py
│   ├── introspection.py
│   └── sample_schema.sql
├── models/
│   ├── auth_store.py
│   └── history_store.py
├── pages/
├── services/
│   ├── insight_service.py
│   ├── query_service.py
│   └── sql_validator.py
├── utils/
│   ├── config.py
│   └── styles.py
├── .env.example
├── requirements.txt
└── README.md
```

## Database Schema

The sample analytics schema contains:

- `customers(customer_id, customer_name, region, segment, created_at)`
- `products(product_id, product_name, category, unit_cost, unit_price)`
- `orders(order_id, customer_id, order_date, status)`
- `order_items(order_item_id, order_id, product_id, quantity, discount)`

Revenue can be calculated as:

```sql
quantity * unit_price * (1 - discount)
```

Profit can be calculated as:

```sql
quantity * ((unit_price * (1 - discount)) - unit_cost)
```

## Setup

1. Create a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Configure environment variables.

```bash
copy .env.example .env
```

Set `GEMINI_API_KEY` in `.env`.

4. Load the sample MySQL database.

```bash
mysql -u root -p < database/sample_schema.sql
```

Or use the Python loader:

```bash
python -m database.load_sample_data --host localhost --port 3306 --username root --password your_mysql_password
```

5. Run the application.

```bash
streamlit run app.py
```

## Example Questions

- Show monthly sales trend
- Top 10 customers by revenue
- Which products generated highest profit
- Average order value by region

## Production Deployment Guide

See [DEPLOYMENT.md](DEPLOYMENT.md) for full deployment steps. Use the following checklist before production:

- Store secrets in your deployment platform, not in `.env`.
- Use a dedicated MySQL read-only user for analytics execution.
- Require TLS for MySQL connectivity.
- Rotate `APP_SECRET_KEY` and database passwords.
- Put the app behind SSO or your enterprise identity provider if needed.
- Move metadata storage from SQLite to managed Postgres for multi-instance deployments.
- Add network allowlists between the app host and MySQL.
- Enable application logs and query audit retention.
- Set `QUERY_ROW_LIMIT` based on warehouse capacity.

## Notes

Generated SQL is validated before execution and only single `SELECT` or `WITH` statements are allowed. The validator blocks destructive and privileged SQL keywords, but production deployments should still use a read-only MySQL account as a hard database-level control.
