import os, sqlite3
from pathlib import Path
DB_PATH = os.getenv("DATABASE_PATH", str(Path(__file__).with_name("business.db")))

def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT NOT NULL,
            role TEXT NOT NULL, message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT NOT NULL,
            name TEXT, details TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

def save_message(phone, role, message):
    with connect() as db:
        db.execute("INSERT INTO messages(phone, role, message) VALUES (?, ?, ?)", (phone, role, message))

def save_lead(phone, name, details):
    with connect() as db:
        db.execute("INSERT INTO leads(phone, name, details) VALUES (?, ?, ?)", (phone, name, details))

def get_messages(limit=100):
    with connect() as db:
        return db.execute("SELECT * FROM messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

def get_leads(limit=100):
    with connect() as db:
        return db.execute("SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
