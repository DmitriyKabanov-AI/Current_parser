import json
import os
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from unittest.mock import patch

import psycopg2
from scripts.currency_parser import ROOT, transform, fetch_data, save_to_csv, save_to_postgres


def sample(value=60, day=1, nominal=100):
    return {"Date": f"2026-07-{day:02d}T00:00:00+03:00",
            "Valute": {"JPY": {"Value": value, "Previous": 50, "Nominal": nominal}}}


class CurrencyTests(unittest.TestCase):
    def test_snapshot_date(self):
        rows = transform(sample())
        self.assertEqual(rows[0][0], date(2026, 7, 1))
        with tempfile.TemporaryDirectory() as d:
            f = save_to_csv(rows, Path(d))
            self.assertEqual(f.name, "currency_rates_20260701.csv")
            self.assertIn("2026-07-01,JPY,100,60,50", f.read_text())

    def test_invalid_nominal(self):
        for units in (0, -1, 0.1):
            with self.assertRaises(ValueError):
                transform(sample(nominal=units))

    @patch("scripts.currency_parser.requests.get")
    def test_http(self, request):
        fetch_data()
        self.assertIn("timeout", request.call_args.kwargs)
        request.return_value.raise_for_status.assert_called_once()

    @unittest.skipUnless(os.getenv("CURRENCY_TEST_DB"), "Set CURRENCY_TEST_DB to a test database")
    def test_history(self):
        with closing(psycopg2.connect(dbname=os.environ["CURRENCY_TEST_DB"])) as conn:
            with conn, conn.cursor() as cur:
                cur.execute("CREATE TEMP TABLE anchor (id int)")
                cur.execute("SET search_path = pg_temp")
            for v, day in [(60, 1), (60, 1), (62, 1), (65, 2)]:
                save_to_postgres(conn, transform(sample(v, day)))
            with conn.cursor() as cur:
                cur.execute("SELECT rub_per_unit, delta_rub, delta_pct FROM currency_changes ORDER BY rate_date")
                self.assertEqual([tuple(map(float, r)) for r in cur.fetchall()], [(0.62, 0.12, 24), (0.65, 0.15, 30)])
                config = json.loads((ROOT / "frontend/grafana/dashboards/currency_dashboard.json").read_text())
                for panel in config["panels"]:
                    cur.execute(panel["targets"][0]["rawSql"])
                    self.assertEqual(cur.rowcount, 1)
