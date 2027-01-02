"""Run once before the scheduler and the webserver."""
import json
import os
import subprocess
from contextlib import closing
import psycopg2
from scripts.currency_parser import save_to_postgres


def main():
    with closing(psycopg2.connect(dbname="postgres")) as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname='currency'")
            if not cur.fetchone():
                cur.execute("CREATE DATABASE currency")
    with closing(psycopg2.connect(dbname="currency")) as conn:
        save_to_postgres(conn, [])
    subprocess.run(["airflow", "db", "migrate"], check=True)
    users = subprocess.check_output(["airflow", "users", "list", "--output", "json"], text=True)
    if not any(row["username"] == "admin" for row in json.loads(users)):
        subprocess.run(["airflow", "users", "create", "--username", "admin",
                        "--password", os.environ["ADMIN_PASSWORD"], "--role", "Admin",
                        "--firstname", "Local", "--lastname", "Admin",
                        "--email", "admin@example.com"], check=True)


if __name__ == "__main__":
    main()
