import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "jarvis_memory.sqlite3"

def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def initialize():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')),
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")

def add_message(role: str, content: str):
    with connect() as db:
        db.execute("INSERT INTO messages(role, content) VALUES (?, ?)", (role, content))

def recent_messages(limit: int = 12):
    with connect() as db:
        rows = db.execute("SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in reversed(rows)]

def clear_messages():
    with connect() as db:
        db.execute("DELETE FROM messages")
