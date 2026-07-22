import requests
import pandas as pd
from datetime import datetime
import os
from sqlalchemy import create_engine

API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
DB_USER = "airflow"
DB_PASS = "airflow"
DB_HOST = "postgres"   # имя сервиса в Docker-сети
DB_PORT = "5432"
DB_NAME = "currency"
TABLE_NAME = "currency_rates"

def fetch_data():
    response = requests.get(API_URL)
    response.raise_for_status()
    return response.json()

def transform_to_df(raw_data):
    rates = raw_data['Valute']
    rows = []
    for code, info in rates.items():
        rows.append({
            'CharCode': code,
            'Nominal': info['Nominal'],
            'Value': info['Value']
        })
    df = pd.DataFrame(rows)
    df['LoadDate'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return df

def save_to_postgres(df, db_url, table_name):
    engine = create_engine(db_url)
    with engine.connect() as conn:
        # перезаписываем таблицу при каждом запуске, чтобы данные всегда были свежими
        df.to_sql(table_name, conn, if_exists='replace', index=False)
    print(f"Данные сохранены в PostgreSQL: {db_url}, таблица {table_name}")

def save_to_csv(df, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False, encoding='utf-8')
    print(f"CSV сохранён: {path}")

def main():
    print("Загрузка данных с API...")
    raw = fetch_data()
    df = transform_to_df(raw)
    print(f"Загружено {len(df)} валют.")
    
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    CSV_PATH = os.path.join(DATA_DIR, f"currency_rates_{datetime.now().strftime('%Y%m%d')}.csv")
    save_to_csv(df, CSV_PATH)
    
    db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    save_to_postgres(df, db_url, TABLE_NAME)
    print("Готово.")

if __name__ == "__main__":
    main()