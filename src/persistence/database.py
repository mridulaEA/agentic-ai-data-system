"""SQLite database initialization and schema."""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

from src.config import get_settings

logger = logging.getLogger(__name__)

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

CREATE TABLE IF NOT EXISTS audit_log (
    id TEXT PRIMARY KEY,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    actor TEXT DEFAULT 'system',
    details_json TEXT DEFAULT '{}',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS schema_versions (
    id TEXT PRIMARY KEY,
    system_name TEXT NOT NULL,
    table_name TEXT DEFAULT '',
    version_number INTEGER DEFAULT 1,
    schema_hash TEXT NOT NULL,
    fields_json TEXT NOT NULL,
    changes_json TEXT DEFAULT '{}',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS pattern_library (
    id TEXT PRIMARY KEY,
    source_system TEXT NOT NULL,
    target_schema TEXT NOT NULL,
    governance_tier TEXT DEFAULT 'tier_1',
    risk_level TEXT DEFAULT 'low',
    confidence_threshold REAL DEFAULT 0.90,
    description TEXT DEFAULT '',
    created_at TEXT DEFAULT (datetime('now'))
);
"""

# Governance columns to add to schema_mappings for migration
_GOVERNANCE_COLUMNS = [
    ("governance_tier", "TEXT DEFAULT 'tier_1'"),
    ("risk_level", "TEXT DEFAULT 'low'"),
    ("approval_status", "TEXT DEFAULT 'pending'"),
    ("confidence_route", "TEXT DEFAULT 'standard'"),
    ("approved_by", "TEXT"),
    ("rejection_reason", "TEXT"),
    ("version", "INTEGER DEFAULT 1"),
    ("pattern_id", "TEXT"),
]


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

    # Migrate: add governance columns to schema_mappings if missing
    for col_name, col_def in _GOVERNANCE_COLUMNS:
        try:
            conn.execute(f"ALTER TABLE schema_mappings ADD COLUMN {col_name} {col_def}")
            conn.commit()
            logger.info("Added column %s to schema_mappings", col_name)
        except sqlite3.OperationalError:
            pass  # Column already exists

    conn.close()
