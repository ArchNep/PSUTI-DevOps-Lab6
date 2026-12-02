import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(os.getenv("DATABASE_PATH", "/data/flashcards.db"))

SEED_CARDS = [
    ("こんにちは", "hello"),
    ("ありがとう", "thank you"),
    ("水", "water"),
    ("猫", "cat"),
    ("犬", "dog"),
    ("本", "book"),
    ("学校", "school"),
    ("友達", "friend"),
    ("食べる", "to eat"),
    ("大きい", "big"),
]


@contextmanager
def get_connection(db_path: str | Path = DEFAULT_DB_PATH):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                front TEXT NOT NULL,
                back TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        count = connection.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
        if count == 0:
            connection.executemany(
                "INSERT INTO cards (front, back) VALUES (?, ?)", SEED_CARDS
            )


def row_to_dict(row: sqlite3.Row) -> dict:
    return dict(row)
