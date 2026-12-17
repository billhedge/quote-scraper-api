import json
import sqlite3
from pathlib import Path

from quotescraper.data import Quote
from quotescraper.exceptions import StorageError

DEFAULT_DB = Path("quotes.sqlite")

SCHEMA = """
CREATE TABLE IF NOT EXISTS quotes (
    id     INTEGER PRIMARY KEY,
    text   TEXT NOT NULL,
    author TEXT NOT NULL,
    tags   TEXT NOT NULL,                       -- a JSON array of strings
    UNIQUE(text, author) ON CONFLICT IGNORE     -- the rule that makes repeat scrapes harmless
)
"""


def connect(db_path: Path) -> sqlite3.Connection:
    """Open the database and make sure the table exists."""
    try:
        conn = sqlite3.connect(db_path)
        conn.execute(SCHEMA)
        return conn
    except sqlite3.Error as e:
        raise StorageError(f"Unable to open database file {db_path}: {e}") from e


def save_quotes(conn: sqlite3.Connection, quotes: list[Quote]) -> int:
    """Insert quotes not already stored; return how many were new."""
    rows: list[tuple[str, str, str]] = []
    rows.extend((quote.text, quote.author, json.dumps(list(quote.tags))) for quote in quotes)
    with conn:  # one transaction: commit or roll back as a unit
        cursor = conn.executemany("INSERT INTO quotes (text, author, tags) VALUES (?, ?, ?)", rows)
    return cursor.rowcount


def load_quotes(conn: sqlite3.Connection) -> list[Quote]:
    """Every stored quote, in the order first saved."""
    rows = conn.execute("SELECT text, author, tags FROM quotes ORDER BY id").fetchall()
    return [Quote(text, author, tuple(json.loads(tags))) for text, author, tags in rows]
