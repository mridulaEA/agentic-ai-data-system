"""SQLite database initialization and schema."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from src.config import get_settings

_DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS schema_mappings (
    id TEXT PRIMARY KEY,
    source_system TEXT NOT NULL,
    source_table TEXT DEFAULT '',
    target_schema TEXT NOT NULL,
    confidence_score REAL DEFAULT 0.0,
    mapping_json TEXT NOT NULL,
    approved INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS discovered_schemas (
    id TEXT PRIMARY KEY,
    system_name TEXT NOT NULL,
    table_name TEXT DEFAULT '',
    schema_json TEXT NOT NULL,
    discovered_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    job_type TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    created_at TEXT DEFAULT (datetime('now')),
    completed_at TEXT,
    result_json TEXT,
    error TEXT,
    metadata_json TEXT DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS normalized_records (
    id TEXT PRIMARY KEY,
    source_system TEXT NOT NULL,
    target_schema TEXT NOT NULL,
    record_json TEXT NOT NULL,
    quality_score REAL,
    indexed INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
);
"""


def get_db() -> sqlite3.Connection:
    settings = get_settings()
    db_path = settings.sqlite_path
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    conn.executescript(_DB_SCHEMA)
    conn.commit()
    conn.close()
