"""
db.py - Database connection and table creation for the To-Do CLI App
"""

import sqlite3
import os

DB_NAME = "tasks.db"


def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # allows column access by name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db():
    """Creates all required tables if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email    TEXT UNIQUE NOT NULL,
            mobile   TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Create tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            status     TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'done')),
            created_at TEXT NOT NULL,
            due_date   TEXT,
            user_id    INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()