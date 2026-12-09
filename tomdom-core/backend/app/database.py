from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterator

from .config import DB_PATH


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


def initialize_database() -> None:
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL,
                distance_km REAL NOT NULL CHECK(distance_km >= 0 AND distance_km <= 20),
                source_name TEXT NOT NULL,
                source_url TEXT NOT NULL UNIQUE,
                deadline TEXT,
                contact TEXT,
                status TEXT NOT NULL DEFAULT 'new'
                    CHECK(status IN ('new','reviewing','go','conditional','no_go','contacted','won','lost')),
                assessment TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_leads_status_created ON leads(status, created_at DESC)"
        )


def get_db() -> Iterator[sqlite3.Connection]:
    db = connect()
    try:
        yield db
    finally:
        db.close()
