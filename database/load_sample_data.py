from pathlib import Path

from sqlalchemy import create_engine, text

from database.connection import MySQLConnectionConfig, build_mysql_url


def load_sample_data(host: str, port: int, username: str, password: str) -> None:
    config = MySQLConnectionConfig(host=host, port=port, username=username, password=password)
    engine = create_engine(build_mysql_url(config), isolation_level="AUTOCOMMIT")
    sql_path = Path(__file__).with_name("sample_schema.sql")
    statements = [statement.strip() for statement in sql_path.read_text(encoding="utf-8").split(";") if statement.strip()]
    with engine.connect() as conn:
        for statement in statements:
            conn.execute(text(statement))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Load the NL to SQL sample MySQL dataset.")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--username", default="root")
    parser.add_argument("--password", required=True)
    args = parser.parse_args()
    load_sample_data(args.host, args.port, args.username, args.password)
    print("Loaded sample database: nl_sql_analytics")
