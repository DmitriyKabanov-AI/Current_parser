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

def wait_for_postgres(max_retries=30, delay=2):
    """Ожидает доступность PostgreSQL."""
    for i in range(max_retries):
        try:
            engine = create_engine(DB_URL)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("PostgreSQL доступен.")
            return True
        except Exception as e:
            print(f"Ожидание PostgreSQL ({i+1}/{max_retries}): {e}")
            time.sleep(delay)
    print("PostgreSQL не ответил вовремя.")
    return False

def is_db_initialized():
    """Проверяет, инициализирована ли база Airflow (наличие таблицы 'dag')."""
    if Path(FLAG_FILE).exists():
        return True
    try:
        engine = create_engine(DB_URL)
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        # В Airflow 2.x есть таблица 'dag' — это надёжный признак инициализации
        if 'dag' in tables:
            return True
    except Exception as e:
        print(f"Ошибка при проверке БД: {e}")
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

def migrate_db():
    """Обновляет схему БД, если таблицы уже существуют."""
    print("Обновление схемы базы данных (migrate)...")
    subprocess.run(["airflow", "db", "migrate"], check=True)
    print("Схема обновлена.")

def main():
    if not wait_for_postgres():
        print("Не удалось дождаться PostgreSQL. Завершение.")
        sys.exit(1)

    if not is_db_initialized():
        initialize_db()
    else:
        print("База данных уже инициализирована. Выполняю migrate для обновления...")
        migrate_db()

    # Запускаем переданную команду (webserver или scheduler)
    if len(sys.argv) > 1:
        cmd = ["airflow"] + sys.argv[1:]
        print(f"Запуск команды: {' '.join(cmd)}")
        os.execvp(cmd[0], cmd)
    else:
        print("Команда не указана, запускаем webserver по умолчанию")
        os.execvp("airflow", ["airflow", "webserver"])

if __name__ == "__main__":
    main()