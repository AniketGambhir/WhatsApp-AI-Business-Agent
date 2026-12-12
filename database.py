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
        db.execute("""CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT NOT NULL, message TEXT NOT NULL,
            scheduled_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
            error TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            sent_at TEXT)""")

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

def create_reminder(phone, message, scheduled_at):
    with connect() as db:
        cur = db.execute("INSERT INTO reminders(phone, message, scheduled_at) VALUES (?, ?, ?)",
                         (phone, message, scheduled_at))
        return cur.lastrowid

def list_reminders(limit=100):
    with connect() as db:
        return db.execute("SELECT * FROM reminders ORDER BY scheduled_at DESC LIMIT ?", (limit,)).fetchall()

def get_due_reminders():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    with connect() as db:
        return db.execute("SELECT * FROM reminders WHERE status='pending' AND scheduled_at<=? ORDER BY scheduled_at LIMIT 20", (now,)).fetchall()

def mark_reminder_sent(reminder_id):
    from datetime import datetime
    with connect() as db:
        db.execute("UPDATE reminders SET status='sent', sent_at=? WHERE id=?",
                   (datetime.utcnow().isoformat(), reminder_id))

def mark_reminder_failed(reminder_id, error):
    with connect() as db:
        db.execute("UPDATE reminders SET status='failed', error=? WHERE id=?", (error, reminder_id))

def cancel_reminder(reminder_id):
    with connect() as db:
        cur = db.execute("UPDATE reminders SET status='cancelled' WHERE id=? AND status='pending'", (reminder_id,))
        return cur.rowcount > 0
