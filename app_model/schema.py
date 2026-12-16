
"""
schema.py - Week 10: create the tables.
"""


import email


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            totp_secret   TEXT,
            email         TEXT,
            bio           TEXT,
            preferences    TEXT
        )
    """)
    for col in ("totp_secret", "email", "bio", "preferences"):
        try:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")
        except Exception:
            pass  # Column already exists
    conn.commit()