import time
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from ai.gemini_client import GeminiClient
from database.connection import MySQLConnectionConfig, build_mysql_engine, test_connection
from database.introspection import get_databases, get_schema_context, get_tables
from models.auth_store import AuthStore
from models.history_store import HistoryStore
from services.dashboard_service import load_product_performance, load_sales_kpis, load_sales_trend
from services.insight_service import generate_business_insights
from services.query_service import execute_select_query, explain_sql, generate_sql_from_question
from services.sql_validator import SQLValidationError
from utils.config import get_settings
from utils.styles import apply_global_styles


settings = get_settings()
auth_store = AuthStore(settings.auth_db_path)
history_store = HistoryStore(settings.auth_db_path)


def init_state() -> None:
    defaults = {
        "authenticated": False,
        "user": None,
        "mysql_config": None,
        "selected_database": None,
        "last_sql": "",
        "last_result": pd.DataFrame(),
        "schema_context": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def login_screen() -> None:
    st.markdown("<div class='auth-shell'>", unsafe_allow_html=True)
    st.title("Natural Language SQL Analytics")
    st.caption("Enterprise analytics workspace powered by schema-aware SQL generation.")

    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            user = auth_store.authenticate(email, password)
            if user:
                st.session_state.authenticated = True
                st.session_state.user = user
                st.rerun()
            st.error("Invalid email or password.")

    with tab_register:
        with st.form("register_form"):
            name = st.text_input("Full name")
            email = st.text_input("Work email")
            password = st.text_input("Create password", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            try:
                auth_store.register(name, email, password)
                st.success("Account created. Sign in to continue.")
            except ValueError as exc:
                st.error(str(exc))
    st.markdown("</div>", unsafe_allow_html=True)


def sidebar() -> None:
    with st.sidebar:
        st.markdown("### NL to SQL Analytics")
        st.caption(f"Signed in as {st.session_state.user['name']}")
        if st.button("Sign out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

        st.divider()
        st.subheader("MySQL Connection")
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", value=3306, min_value=1, max_value=65535)
        username = st.text_input("Username", value="root")
        password = st.text_input("Password", type="password")

        if st.button("Connect", use_container_width=True):
            config = MySQLConnectionConfig(host, int(port), username, password, None)
            ok, message = test_connection(config)
            if ok:
                st.session_state.mysql_config = config
                st.success(message)
            else:
                st.error(message)

        if st.session_state.mysql_config:
            base_engine = build_mysql_engine(st.session_state.mysql_config)
            databases = get_databases(base_engine)
            if not databases:
                st.warning("No user databases found for this MySQL account.")
                return
            selected = st.selectbox(
                "Database",
                databases,
                index=databases.index(st.session_state.selected_database) if st.session_state.selected_database in databases else 0,
            )
            if selected:
                st.session_state.selected_database = selected
                st.session_state.mysql_config = st.session_state.mysql_config.with_database(selected)
                engine = build_mysql_engine(st.session_state.mysql_config)
                tables = get_tables(engine, selected)
                st.caption(f"{len(tables)} tables discovered")
                for table in tables[:20]:
                    st.write(f"- {table}")


def kpi_card(label: str, value: str, delta: str | None = None) -> None:
    delta_html = f"<span class='kpi-delta'>{delta}</span>" if delta else ""
    st.markdown(
        f"<div class='kpi-card'><span>{label}</span><strong>{value}</strong>{delta_html}</div>",
        unsafe_allow_html=True,
    )


def render_dashboard(df: pd.DataFrame) -> None:
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    date_cols = df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns.tolist()
    object_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Rows Returned", f"{len(df):,}")
    with col2:
        kpi_card("Numeric Columns", f"{len(numeric_cols):,}")
    with col3:
        kpi_card("Dimensions", f"{len(object_cols):,}")
    with col4:
        kpi_card("Generated At", datetime.now().strftime("%H:%M"))

    if df.empty:
        st.info("No records returned for this query.")
        return

    if numeric_cols:
        st.subheader("Interactive Analysis")
        chart_col, metric_col = st.columns([2, 1])
        with chart_col:
            x_col = st.selectbox("X axis", date_cols + object_cols + numeric_cols, key="chart_x")
            y_col = st.selectbox("Y axis", numeric_cols, key="chart_y")
            chart_type = st.radio("Chart", ["Bar", "Line", "Scatter"], horizontal=True)
            if chart_type == "Line":
                fig = px.line(df, x=x_col, y=y_col, markers=True)
            elif chart_type == "Scatter":
                fig = px.scatter(df, x=x_col, y=y_col)
            else:
                fig = px.bar(df, x=x_col, y=y_col)
            fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=35, b=10), height=420)
            st.plotly_chart(fig, use_container_width=True)
        with metric_col:
            metric = st.selectbox("Metric", numeric_cols)
            kpi_card("Total", f"{df[metric].sum():,.2f}")
            kpi_card("Average", f"{df[metric].mean():,.2f}")
            kpi_card("Maximum", f"{df[metric].max():,.2f}")


def render_business_overview(engine) -> None:
    try:
        kpis = load_sales_kpis(engine)
        sales_trend = load_sales_trend(engine)
        product_performance = load_product_performance(engine)
    except Exception:
        return

    st.subheader("Business Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Total Revenue", f"${kpis['total_revenue']:,.2f}")
    with col2:
        kpi_card("Total Orders", f"{kpis['total_orders']:,}")
    with col3:
        kpi_card("Average Order Value", f"${kpis['average_order_value']:,.2f}")
    with col4:
        kpi_card("Customer Count", f"{kpis['customer_count']:,}")

    chart_col, product_col = st.columns([1.4, 1])
    with chart_col:
        fig = px.line(sales_trend, x="month", y="revenue", markers=True, title="Sales Trend")
        fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=40, b=10), height=360)
        st.plotly_chart(fig, use_container_width=True)
    with product_col:
        fig = px.bar(product_performance, x="revenue", y="product_name", color="category", orientation="h", title="Product Performance")
        fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=40, b=10), height=360, yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)


def analytics_workspace() -> None:
    st.title("Analytics Command Center")
    st.caption("Ask business questions in English, review generated SQL, execute safely, and turn results into insights.")

    if not st.session_state.mysql_config or not st.session_state.selected_database:
        st.info("Connect to a MySQL database from the sidebar to begin.")
        return

    engine = build_mysql_engine(st.session_state.mysql_config)
    gemini = GeminiClient(settings.gemini_api_key)
    schema_context = get_schema_context(engine, st.session_state.selected_database)
    st.session_state.schema_context = schema_context
    render_business_overview(engine)

    examples = [
        "Show monthly sales trend",
        "Top 10 customers by revenue",
        "Which products generated highest profit",
        "Average order value by region",
    ]

    question = st.text_area("Business question", placeholder=examples[0], height=110)
    example_cols = st.columns(len(examples))
    for idx, example in enumerate(examples):
        if example_cols[idx].button(example, use_container_width=True):
            question = example

    col_generate, col_run = st.columns([1, 1])
    with col_generate:
        generate_clicked = st.button("Generate SQL", type="primary", use_container_width=True)
    with col_run:
        run_clicked = st.button("Run SQL", use_container_width=True)

    if generate_clicked:
        if not question.strip():
            st.warning("Enter a business question.")
        else:
            with st.spinner("Generating schema-aware SQL..."):
                st.session_state.last_sql = generate_sql_from_question(gemini, question, schema_context)

    sql = st.text_area("Generated SQL", value=st.session_state.last_sql, height=170)
    st.session_state.last_sql = sql

    if run_clicked and sql.strip():
        start = time.perf_counter()
        try:
            result = execute_select_query(engine, sql, row_limit=settings.query_row_limit)
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            st.session_state.last_result = result
            history_store.add(
                user_id=st.session_state.user["id"],
                question=question,
                generated_sql=sql,
                execution_time_ms=elapsed_ms,
            )
            st.success(f"Query completed in {elapsed_ms} ms.")
        except SQLValidationError as exc:
            st.error(f"SQL blocked: {exc}")
        except Exception as exc:
            st.error(f"Query failed: {exc}")

    if st.session_state.last_result is not None and not st.session_state.last_result.empty:
        df = st.session_state.last_result
        st.subheader("Results")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Export CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="query_results.csv",
            mime="text/csv",
        )
        render_dashboard(df)

        insight_tab, explain_tab = st.tabs(["AI Business Insights", "Query Explanation"])
        with insight_tab:
            if st.button("Generate Insights", use_container_width=True):
                with st.spinner("Analyzing result set..."):
                    try:
                        st.markdown(generate_business_insights(gemini, question, sql, df))
                    except Exception as exc:
                        st.error(f"Insight generation failed: {exc}")
        with explain_tab:
            if st.button("Explain Query", use_container_width=True):
                with st.spinner("Explaining SQL..."):
                    try:
                        st.markdown(explain_sql(gemini, sql, schema_context))
                    except Exception as exc:
                        st.error(f"Query explanation failed: {exc}")


def schema_browser() -> None:
    st.title("Schema Browser")
    if not st.session_state.mysql_config or not st.session_state.selected_database:
        st.info("Connect to a database first.")
        return
    engine = build_mysql_engine(st.session_state.mysql_config)
    st.code(get_schema_context(engine, st.session_state.selected_database), language="text")


def history_page() -> None:
    st.title("Query History")
    rows = history_store.list_for_user(st.session_state.user["id"])
    if not rows:
        st.info("No query history yet.")
        return
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def main() -> None:
    st.set_page_config(page_title="NL to SQL Analytics", layout="wide", initial_sidebar_state="expanded")
    init_state()
    apply_global_styles()
    if not st.session_state.authenticated:
        login_screen()
        return

    sidebar()
    page = st.sidebar.radio("Navigation", ["Analytics", "Schema Browser", "Query History"])
    if page == "Analytics":
        analytics_workspace()
    elif page == "Schema Browser":
        schema_browser()
    else:
        history_page()


if __name__ == "__main__":
    main()
