import csv
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'
sys.path.insert(0, str(SRC))

import store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / 'nested' / 'history.sqlite3'

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_records_and_lists_newest_first(self):
        store.record_conversion(self.db_path, 21.0, 'C', 69.8, 'F')
        store.record_conversion(self.db_path, 32.0, 'F', 0.0, 'C')
        rows = store.list_history(self.db_path)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['from_unit'], 'F')
        self.assertEqual(rows[1]['from_unit'], 'C')

    def test_limit_is_applied(self):
        for value in range(5):
            store.record_conversion(self.db_path, float(value), 'C', float(value), 'C')
        rows = store.list_history(self.db_path, limit=2)
        self.assertEqual(len(rows), 2)

    def test_export_csv_writes_oldest_first(self):
        store.record_conversion(self.db_path, 21.0, 'C', 69.8, 'F')
        store.record_conversion(self.db_path, 32.0, 'F', 0.0, 'C')
        destination = Path(self.temp_dir.name) / 'exports' / 'history.csv'
        count = store.export_csv(self.db_path, destination)
        self.assertEqual(count, 2)
        with destination.open(newline='', encoding='utf-8') as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0][0], 'input_value')
        self.assertEqual(rows[1][1], 'C')
        self.assertEqual(rows[2][1], 'F')


if __name__ == '__main__':
    unittest.main()
