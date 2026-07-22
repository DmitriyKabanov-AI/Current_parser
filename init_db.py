#!/usr/bin/env python3
import os
import subprocess
import sys
import time
from pathlib import Path
from sqlalchemy import create_engine, inspect, text

FLAG_FILE = "/opt/airflow/.db_initialized"
DB_URL = os.getenv("AIRFLOW__DATABASE__SQL_ALCHEMY_CONN",
                   "postgresql+psycopg2://airflow:airflow@postgres/airflow")

# Для создания базы currency подключимся к системной БД postgres
ADMIN_DB_URL = "postgresql+psycopg2://airflow:airflow@postgres/postgres"
CURRENCY_DB = "currency"

def wait_for_postgres(max_retries=30, delay=2):
    for i in range(max_retries):
        try:
            engine = create_engine(ADMIN_DB_URL)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("PostgreSQL доступен.")
            return True
        except Exception as e:
            print(f"Ожидание PostgreSQL ({i+1}/{max_retries}): {e}")
            time.sleep(delay)
    print("PostgreSQL не ответил вовремя.")
    return False

def ensure_currency_db_exists():
    """Создаёт базу currency, если её нет."""
    print("Проверка наличия базы данных currency...")
    try:
        # Подключаемся к postgres (системная БД)
        engine = create_engine(ADMIN_DB_URL)
        with engine.connect() as conn:
            # Проверяем, существует ли база
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{CURRENCY_DB}'"))
            exists = result.scalar() is not None
            if not exists:
                print(f"База данных {CURRENCY_DB} не найдена. Создаём...")
                # Отключаем autocommit для выполнения DDL
                conn.execute(text("COMMIT"))
                conn.execute(text(f"CREATE DATABASE {CURRENCY_DB}"))
                print(f"База данных {CURRENCY_DB} создана.")
            else:
                print(f"База данных {CURRENCY_DB} уже существует.")
    except Exception as e:
        print(f"Ошибка при создании базы {CURRENCY_DB}: {e}")
        raise

def is_airflow_db_initialized():
    if Path(FLAG_FILE).exists():
        return True
    try:
        engine = create_engine(DB_URL)
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        if 'dag' in tables:
            return True
    except Exception as e:
        print(f"Ошибка при проверке БД Airflow: {e}")
        return False
    return False

def initialize_airflow_db():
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
    if not wait_for_postgres():
        print("Не удалось дождаться PostgreSQL. Завершение.")
        sys.exit(1)

    # Создаём базу currency, если её нет
    ensure_currency_db_exists()

    # Инициализируем Airflow (только если не инициализирован)
    if not is_airflow_db_initialized():
        initialize_airflow_db()
    else:
        print("База данных Airflow уже инициализирована.")

    # Запускаем переданную команду
    if len(sys.argv) > 1:
        cmd = ["airflow"] + sys.argv[1:]
        print(f"Запуск команды: {' '.join(cmd)}")
        os.execvp(cmd[0], cmd)
    else:
        print("Команда не указана, запускаем webserver по умолчанию")
        os.execvp("airflow", ["airflow", "webserver"])

if __name__ == "__main__":
    main()