"""Testes isolados do cálculo da Sequência Invicta e integridade do SQLite."""
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import core.database as database


class DatabaseStreakTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_name = database.DB_NAME
        database.DB_NAME = str(Path(self.temp_dir.name) / "aion_test.db")
        database.init_db()

    def tearDown(self):
        database.DB_NAME = self.original_db_name
        self.temp_dir.cleanup()

    def add_report(self, day, efficiency):
        database.salvar_relatorio(
            day.isoformat(), 4, round(efficiency / 25), efficiency,
            "TESTE", "Registro automatizado"
        )

    def test_same_day_reports_count_as_one_day(self):
        today = date.today()
        self.add_report(today, 100)
        self.add_report(today, 25)
        self.assertEqual(database.calcular_streak(), 1)

    def test_consecutive_valid_days_are_counted(self):
        today = date.today()
        self.add_report(today - timedelta(days=1), 75)
        self.add_report(today, 100)
        self.assertEqual(database.calcular_streak(), 2)

    def test_day_below_threshold_breaks_streak(self):
        today = date.today()
        self.add_report(today - timedelta(days=2), 100)
        self.add_report(today - timedelta(days=1), 50)
        self.add_report(today, 100)
        self.assertEqual(database.calcular_streak(), 1)

    def test_no_valid_report_returns_zero(self):
        self.add_report(date.today(), 74.9)
        self.assertEqual(database.calcular_streak(), 0)


if __name__ == "__main__":
    unittest.main()
