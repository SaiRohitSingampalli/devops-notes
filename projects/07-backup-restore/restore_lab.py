"""Self-contained SQLite backup/restore exercise using temporary synthetic data."""
import json
from pathlib import Path
import sqlite3
import tempfile
import time


def run():
    with tempfile.TemporaryDirectory(prefix='field-guide-backup-') as directory:
        root = Path(directory)
        with sqlite3.connect(root / 'source.db') as source:
            source.execute('CREATE TABLE orders (id INTEGER PRIMARY KEY, amount_cents INTEGER NOT NULL)')
            source.executemany('INSERT INTO orders VALUES (?, ?)', [(1, 500), (2, 250), (3, 500)])
            source.commit()
            expected = source.execute('SELECT COUNT(*), SUM(amount_cents) FROM orders').fetchone()
            with sqlite3.connect(root / 'backup.db') as backup:
                source.backup(backup)
            source.execute('DELETE FROM orders WHERE id = 2')
            source.commit()
            damaged = source.execute('SELECT COUNT(*), SUM(amount_cents) FROM orders').fetchone()
        started = time.monotonic()
        with sqlite3.connect(root / 'backup.db') as backup:
            with sqlite3.connect(root / 'restored.db') as restored:
                backup.backup(restored)
                actual = restored.execute('SELECT COUNT(*), SUM(amount_cents) FROM orders').fetchone()
                integrity = restored.execute('PRAGMA integrity_check').fetchone()[0]
        if actual != expected or damaged == expected or integrity != 'ok':
            raise RuntimeError('restore verification failed')
        return {'expected_rows_and_cents': expected, 'damaged_rows_and_cents': damaged,
                'restored_rows_and_cents': actual, 'integrity': integrity,
                'restore_and_check_seconds': round(time.monotonic() - started, 6),
                'scope': 'tiny local synthetic database; not a production RTO measurement',
                'temporary_files_removed_on_exit': True}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
