'''SQLite persistence and CSV export for tempconv.'''

from __future__ import annotations

import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS conversions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    input_value REAL NOT NULL,
    from_unit TEXT NOT NULL,
    output_value REAL NOT NULL,
    to_unit TEXT NOT NULL,
    created_at TEXT NOT NULL
)
'''


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    if str(path) != ':memory:':
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn


def record_conversion(
    db_path: str | Path,
    input_value: float,
    from_unit: str,
    output_value: float,
    to_unit: str,
) -> None:
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with connect(db_path) as conn:
        conn.execute(
            '''
            INSERT INTO conversions
                (input_value, from_unit, output_value, to_unit, created_at)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (input_value, from_unit, output_value, to_unit, timestamp),
        )


def list_history(db_path: str | Path, limit: int = 20) -> list[sqlite3.Row]:
    with connect(db_path) as conn:
        cursor = conn.execute(
            '''
            SELECT input_value, from_unit, output_value, to_unit, created_at
            FROM conversions
            ORDER BY id DESC
            LIMIT ?
            ''',
            (limit,),
        )
        return list(cursor.fetchall())


def export_csv(db_path: str | Path, destination: Path) -> int:
    rows = list_history(db_path, limit=1_000_000)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['input_value', 'from_unit', 'output_value', 'to_unit', 'created_at'])
        for row in reversed(rows):
            writer.writerow(
                [
                    row['input_value'],
                    row['from_unit'],
                    row['output_value'],
                    row['to_unit'],
                    row['created_at'],
                ]
            )
    return len(rows)
