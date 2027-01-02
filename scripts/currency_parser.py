"""Load one published CBR snapshot, keeping historical dates intact."""
import csv
import os
import re
from contextlib import closing
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile

import psycopg2
import requests

ROOT = Path(__file__).resolve().parents[1]
API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
UPSERT = """
INSERT INTO currency_history AS h (rate_date, charcode, nominal, value_rub, previous_rub)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (rate_date, charcode) DO UPDATE SET
    nominal=excluded.nominal, value_rub=excluded.value_rub,
    previous_rub=excluded.previous_rub, loaded_at=now()
WHERE (h.nominal, h.value_rub, h.previous_rub) IS DISTINCT FROM
      (excluded.nominal, excluded.value_rub, excluded.previous_rub)
"""


def fetch_data():
    response = requests.get(API_URL, timeout=(5, 30))
    response.raise_for_status()
    return response.json(parse_float=Decimal)


def positive(value):
    number = Decimal(str(value))
    if not number.is_finite() or number <= 0:
        raise ValueError("Rate and nominal must be positive")
    return number


def transform(raw):
    day = datetime.fromisoformat(raw["Date"]).date()
    if not raw["Valute"]:
        raise ValueError("Empty CBR snapshot")
    rows = []
    for code, item in sorted(raw["Valute"].items()):
        if not re.fullmatch("[A-Z]{3}", code) or item.get("CharCode", code) != code:
            raise ValueError("Invalid currency code")
        units = positive(item["Nominal"])
        if units != int(units):
            raise ValueError("Nominal must be an integer")
        previous = item.get("Previous")
        rows.append((day, code, int(units), positive(item["Value"]),
                     None if previous is None else positive(previous)))
    return rows


def save_to_postgres(conn, rows):
    with conn, conn.cursor() as cur:
        cur.execute((ROOT / "db/init/01_schema.sql").read_text(encoding="utf-8"))
        cur.executemany(UPSERT, rows)


def save_to_csv(rows, directory):
    directory.mkdir(parents=True, exist_ok=True)
    dest = directory / f"currency_rates_{rows[0][0]:%Y%m%d}.csv"
    with NamedTemporaryFile("w", dir=directory, encoding="utf-8", newline="", delete=False) as f:
        writer = csv.writer(f)
        writer.writerow(["RateDate", "CharCode", "Nominal", "Value", "Previous"])
        writer.writerows(rows)
    os.replace(f.name, dest)
    return dest


def main():
    rows = transform(fetch_data())
    with closing(psycopg2.connect(dbname="currency", connect_timeout=10)) as conn:
        save_to_postgres(conn, rows)
    save_to_csv(rows, ROOT / "data/processed")
    return len(rows)


if __name__ == "__main__":
    main()
