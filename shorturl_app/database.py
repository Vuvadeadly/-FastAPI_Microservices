import os
import sqlite3
from pathlib import Path


DATABASE_DIR = Path(
    os.getenv("DATABASE_DIR", Path(__file__).parent / "data")
)

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "shorturl.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_id TEXT NOT NULL UNIQUE,
            full_url TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()