import sqlite3
from datetime import datetime, timezone
from app.config import DB_PATH

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            category TEXT,
            priority TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            resolution TEXT,
            review TEXT,
            created_at TEXT NOT NULL
        )""")
        con.commit()

def create_ticket(description):
    with connect() as con:
        cur = con.execute(
            "INSERT INTO tickets(description, status, created_at) VALUES (?, 'Open', ?)",
            (description, datetime.now(timezone.utc).isoformat()))
        con.commit()
        return int(cur.lastrowid)

def save_analysis(ticket_id, category, priority, resolution, review):
    with connect() as con:
        con.execute("UPDATE tickets SET category=?, priority=?, resolution=?, review=? WHERE id=?",
                    (category, priority, resolution, review, ticket_id))
        con.commit()

def update_status(ticket_id, status):
    if status not in {"Open", "In Review", "Resolved"}:
        raise ValueError("Unsupported status")
    with connect() as con:
        con.execute("UPDATE tickets SET status=? WHERE id=?", (status, ticket_id))
        con.commit()

def list_tickets():
    with connect() as con:
        con.row_factory = sqlite3.Row
        return [dict(row) for row in con.execute("SELECT * FROM tickets ORDER BY id DESC")]
