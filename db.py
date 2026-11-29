
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "Anatrix-AI.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database and tables
def init_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(
                    role IN ('user', 'assistant')
                ),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,

                FOREIGN KEY(chat_id)
                REFERENCES chats(id)
                ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_chat
            ON messages(chat_id, id)
        """)


# Create a new conversation
def create_chat():

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO chats (title, created_at, updated_at)
            VALUES (?, ?, ?)
        """, ("New Chat", now, now))

        return cursor.lastrowid


# Get all conversations
def get_chats():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT id, title, created_at, updated_at
            FROM chats
            ORDER BY updated_at DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# Save a message
def add_message(chat_id, role, content):

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO messages
            (chat_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
        """, (chat_id, role, content, now))

        conn.execute("""
            UPDATE chats
            SET updated_at = ?
            WHERE id = ?
        """, (now, chat_id))


# Update conversation title
def update_chat_title(chat_id, title):

    with get_connection() as conn:

        conn.execute("""
            UPDATE chats
            SET title = ?
            WHERE id = ?
        """, (title, chat_id))


# Retrieve messages from a conversation
def get_messages(chat_id):

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT role, content, created_at
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
        """, (chat_id,)).fetchall()

        return [dict(row) for row in rows]


# Delete a conversation
def delete_chat(chat_id):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM chats
            WHERE id = ?
        """, (chat_id,))

