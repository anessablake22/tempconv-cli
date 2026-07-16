'''Command line temperature converter with SQLite history.'''

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

try:
    from store import export_csv, list_history, record_conversion
except ImportError:  # pragma: no cover - allows package style imports
    from .store import export_csv, list_history, record_conversion

ABSOLUTE_ZERO = {
    'C': -273.15,
    'F': -459.67,
    'K': 0.0,
}

UNIT_NAMES = {
    'C': 'Celsius',
    'F': 'Fahrenheit',
    'K': 'Kelvin',
}


class ConversionError(ValueError):
    '''Raised when a temperature cannot be converted.'''


def parse_temperature(token: str) -> tuple[float, str]:
    text = token.strip().upper()
    if len(text) < 2:
        raise ConversionError('temperature must include a unit, for example 21C')
    unit = text[-1]
    if unit not in ABSOLUTE_ZERO:
        raise ConversionError('unit must be C, F, or K')
    number_text = text[:-1]
    try:
        value = float(number_text)
    except ValueError as exc:
        raise ConversionError(f'invalid number: {number_text}') from exc
    if value < ABSOLUTE_ZERO[unit]:
        raise ConversionError(f'{token} is below absolute zero')
    return value, unit


def normalize_unit(token: str) -> str:
    unit = token.strip().upper()
    if unit not in ABSOLUTE_ZERO:
        raise ConversionError('target unit must be C, F, or K')
    return unit


def convert(value: float, from_unit: str, to_unit: str) -> float:
    from_unit = normalize_unit(from_unit)
    to_unit = normalize_unit(to_unit)
    if value < ABSOLUTE_ZERO[from_unit]:
        raise ConversionError('value is below absolute zero')
    if from_unit == to_unit:
        return value
    if from_unit == 'C':
        kelvin = value + 273.15
    elif from_unit == 'F':
        kelvin = (value - 32.0) * 5.0 / 9.0 + 273.15
    else:
        kelvin = value
    if to_unit == 'C':
        return kelvin - 273.15
    if to_unit == 'F':
        return (kelvin - 273.15) * 9.0 / 5.0 + 32.0
    return kelvin


def format_temperature(value: float) -> str:
    rounded = round(value, 4)
    if rounded == int(rounded):
        return str(int(rounded))
    return f'{rounded:.4f}'.rstrip('0').rstrip('.')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='tempconv',
        description='Convert temperatures and keep a SQLite history.',
    )
    parser.add_argument('value', nargs='?', help='temperature such as 21C or 70F')
    parser.add_argument('--to', dest='target', help='target unit: C, F, or K')
    parser.add_argument(
        '--db',
        default='tempconv.sqlite3',
        help='SQLite database path (default: tempconv.sqlite3)',
    )
    parser.add_argument('--history', action='store_true', help='print recent conversions')
    parser.add_argument('--limit', type=int, default=20, help='history row limit')
    parser.add_argument('--export-csv', metavar='PATH', help='write history to CSV')
    return parser


def print_history(db_path: str, limit: int) -> int:
    rows = list_history(db_path, limit=limit)
    if not rows:
        print('No conversions recorded.')
        return 0
    for row in rows:
        created = row['created_at']
        source = format_temperature(row['input_value']) + row['from_unit']
        target = format_temperature(row['output_value']) + row['to_unit']
        print(f'{created}  {source} -> {target}')
    return 0


def run(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error('--limit must be at least 1')
    if args.history:
        return print_history(args.db, args.limit)
    if args.export_csv:
        count = export_csv(args.db, Path(args.export_csv))
        print(f'Exported {count} rows to {args.export_csv}')
        return 0
    if not args.value:
        parser.error('provide a temperature or use --history/--export-csv')
    if not args.target:
        parser.error('--to is required when converting a temperature')
    try:
        value, from_unit = parse_temperature(args.value)
        to_unit = normalize_unit(args.target)
        result = convert(value, from_unit, to_unit)
        record_conversion(args.db, value, from_unit, result, to_unit)
    except ConversionError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    print(
        f'{format_temperature(value)} {from_unit} = '
        f'{format_temperature(result)} {to_unit}'
    )
    return 0


def main() -> int:
    return run()


if __name__ == '__main__':
    raise SystemExit(main())
