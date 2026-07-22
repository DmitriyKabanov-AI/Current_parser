#!/usr/bin/env python3
import os
import subprocess
import sys
from pathlib import Path
from sqlalchemy import create_engine, inspect

FLAG_FILE = "/opt/airflow/.db_initialized"
DB_URL = os.getenv("AIRFLOW__DATABASE__SQL_ALCHEMY_CONN", 
                   "postgresql+psycopg2://airflow:airflow@postgres/airflow")

def is_db_initialized():
    if Path(FLAG_FILE).exists():
        return True
    try:
        engine = create_engine(DB_URL)
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        if tables:
            return True
    except Exception as e:
        print(f"Ошибка при подключении к БД: {e}")
        return False
    return False

def initialize_db():
    print("Инициализация базы данных Airflow...")
    subprocess.run(["airflow", "db", "init"], check=True)
    print("Создание пользователя admin...")
    subprocess.run([
        "airflow", "users", "create",
        "--username", "admin",
        "--password", "admin",
        "--firstname", "Admin",
        "--lastname", "User",
        "--role", "Admin",
        "--email", "admin@example.com"
    ], check=True)
    with open(FLAG_FILE, 'w') as f:
        f.write("initialized")
    print("Инициализация завершена.")

def main():
    if not is_db_initialized():
        initialize_db()
    else:
        print("База данных уже инициализирована.")

    # Запускаем переданную команду (например, webserver или scheduler)
    if len(sys.argv) > 1:
        cmd = ["airflow"] + sys.argv[1:]   # теперь команда будет "airflow webserver" или "airflow scheduler"
        print(f"Запуск команды: {' '.join(cmd)}")
        os.execvp(cmd[0], cmd)
    else:
        print("Команда не указана, запускаем webserver по умолчанию")
        os.execvp("airflow", ["airflow", "webserver"])

if __name__ == "__main__":
    main()