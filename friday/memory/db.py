"""
FRIDAY 2.0 - SQLite Database Management
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from friday.config import DB_PATH, get_ist_now

def get_db_connection():
    """Returns a connection to the SQLite database with row factory."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes tables in the SQLite database."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Briefings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS briefings (
        id TEXT PRIMARY KEY,
        type TEXT NOT NULL,          -- 'morning', 'evening', 'research', 'adhoc'
        title TEXT NOT NULL,
        summary TEXT,
        content_json TEXT,           -- JSON structured briefing payload
        html_content TEXT,           -- Pre-rendered HTML for email / web view
        email_sent INTEGER DEFAULT 0,
        status TEXT DEFAULT 'pending', -- 'pending', 'completed', 'failed'
        created_at TEXT NOT NULL,
        completed_at TEXT,
        error TEXT
    );
    """)

    # 2. Articles Cache & History (for deduplication and diff detection)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS articles_cache (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT UNIQUE,
        title TEXT NOT NULL,
        summary TEXT,
        source TEXT,
        category TEXT,
        published_at TEXT,
        content_hash TEXT,
        importance_score REAL DEFAULT 0.0,
        seen_in_briefing TEXT,       -- Briefing ID where this was featured
        created_at TEXT NOT NULL
    );
    """)

    # 3. System State Key-Value Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS system_state (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """)

    # 4. Job Execution Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_name TEXT NOT NULL,
        started_at TEXT NOT NULL,
        completed_at TEXT,
        status TEXT NOT NULL,        -- 'running', 'success', 'failed'
        details TEXT,
        error TEXT
    );
    """)

    # 5. User Profile & Preferences
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_profile (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        timezone TEXT NOT NULL,
        interests_json TEXT NOT NULL,
        watchlists_json TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()

# Auto-initialize DB on import
init_db()
