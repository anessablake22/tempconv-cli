import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'
sys.path.insert(0, str(SRC))

import tempconv


class ParseTemperatureTest(unittest.TestCase):
    def test_parses_celsius(self):
        self.assertEqual(tempconv.parse_temperature('21C'), (21.0, 'C'))

    def test_parses_negative_fahrenheit(self):
        self.assertEqual(tempconv.parse_temperature('-40F'), (-40.0, 'F'))

    def test_rejects_missing_unit(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.parse_temperature('21')

    def test_rejects_below_absolute_zero(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.parse_temperature('-300C')


class ConvertTest(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertAlmostEqual(tempconv.convert(21, 'C', 'F'), 69.8, places=4)

    def test_fahrenheit_to_celsius(self):
        self.assertAlmostEqual(tempconv.convert(32, 'F', 'C'), 0.0, places=4)

    def test_kelvin_to_celsius(self):
        self.assertAlmostEqual(tempconv.convert(273.15, 'K', 'C'), 0.0, places=4)

    def test_identity_conversion(self):
        self.assertEqual(tempconv.convert(300, 'K', 'K'), 300)

    def test_rejects_invalid_unit(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.convert(10, 'C', 'X')


class FormatTest(unittest.TestCase):
    def test_formats_integer_result(self):
        self.assertEqual(tempconv.format_temperature(69.8), '69.8')

    def test_trims_trailing_zeroes(self):
        self.assertEqual(tempconv.format_temperature(0.5000), '0.5')


class CliTest(unittest.TestCase):
    def test_conversion_prints_and_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / 'history.sqlite3')
            out = io.StringIO()
            with redirect_stdout(out):
                code = tempconv.run(['21C', '--to', 'F', '--db', db_path])
            self.assertEqual(code, 0)
            self.assertIn('21 C = 69.8 F', out.getvalue())
            rows = tempconv.list_history(db_path)
            self.assertEqual(len(rows), 1)

    def test_bad_value_returns_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = tempconv.run(['21X', '--to', 'F'])
        self.assertEqual(code, 2)
        self.assertIn('error:', err.getvalue())


if __name__ == '__main__':
    unittest.main()
