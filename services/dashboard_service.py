import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def load_sales_kpis(engine: Engine) -> dict:
    query = """
    SELECT
        COALESCE(SUM(oi.quantity * p.unit_price * (1 - oi.discount)), 0) AS total_revenue,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COALESCE(SUM(oi.quantity * p.unit_price * (1 - oi.discount)) / NULLIF(COUNT(DISTINCT o.order_id), 0), 0) AS average_order_value,
        COUNT(DISTINCT o.customer_id) AS customer_count
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    WHERE o.status = 'Completed'
    """
    with engine.connect() as conn:
        return dict(conn.execute(text(query)).mappings().one())


def load_sales_trend(engine: Engine) -> pd.DataFrame:
    query = """
    SELECT
        DATE_FORMAT(o.order_date, '%%Y-%%m-01') AS month,
        SUM(oi.quantity * p.unit_price * (1 - oi.discount)) AS revenue,
        COUNT(DISTINCT o.order_id) AS orders
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    WHERE o.status = 'Completed'
    GROUP BY DATE_FORMAT(o.order_date, '%%Y-%%m-01')
    ORDER BY month
    """
    with engine.connect() as conn:
        return pd.read_sql_query(text(query), conn)


def load_product_performance(engine: Engine) -> pd.DataFrame:
    query = """
    SELECT
        p.category,
        p.product_name,
        SUM(oi.quantity * p.unit_price * (1 - oi.discount)) AS revenue,
        SUM(oi.quantity * ((p.unit_price * (1 - oi.discount)) - p.unit_cost)) AS profit,
        SUM(oi.quantity) AS units_sold
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY p.category, p.product_name
    ORDER BY revenue DESC
    LIMIT 10
    """
    with engine.connect() as conn:
        return pd.read_sql_query(text(query), conn)
