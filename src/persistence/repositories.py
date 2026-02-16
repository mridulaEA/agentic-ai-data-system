"""CRUD operations for schemas, mappings, and jobs."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from src.persistence.database import get_db


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# --- Schema Mappings ---

def save_mapping(mapping: dict) -> str:
    mapping_id = mapping.get("id") or str(uuid.uuid4())[:8]
    conn = get_db()
    conn.execute(
        """INSERT OR REPLACE INTO schema_mappings
           (id, source_system, source_table, target_schema, confidence_score, mapping_json, approved, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            mapping_id,
            mapping.get("source_system", ""),
            mapping.get("source_table", ""),
            mapping.get("target_schema", ""),
            mapping.get("confidence_score", 0.0),
            json.dumps(mapping),
            1 if mapping.get("approved") else 0,
            _now(),
        ),
    )
    conn.commit()
    conn.close()
    return mapping_id


def get_mapping(mapping_id: str) -> Optional[dict]:
    conn = get_db()
    row = conn.execute("SELECT * FROM schema_mappings WHERE id = ?", (mapping_id,)).fetchone()
    conn.close()
    if row:
        result = json.loads(row["mapping_json"])
        result["id"] = row["id"]
        result["approved"] = bool(row["approved"])
        return result
    return None


def list_mappings() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM schema_mappings ORDER BY created_at DESC").fetchall()
    conn.close()
    results = []
    for row in rows:
        m = json.loads(row["mapping_json"])
        m["id"] = row["id"]
        m["approved"] = bool(row["approved"])
        results.append(m)
    return results


def approve_mapping(mapping_id: str) -> bool:
    conn = get_db()
    cur = conn.execute(
        "UPDATE schema_mappings SET approved = 1, updated_at = ? WHERE id = ?",
        (_now(), mapping_id),
    )
    conn.commit()
    conn.close()
    return cur.rowcount > 0


# --- Discovered Schemas ---

def save_discovered_schema(system_name: str, schema: dict) -> str:
    schema_id = f"{system_name.lower()}-{str(uuid.uuid4())[:6]}"
    conn = get_db()
    conn.execute(
        """INSERT OR REPLACE INTO discovered_schemas (id, system_name, table_name, schema_json)
           VALUES (?, ?, ?, ?)""",
        (schema_id, system_name, schema.get("table", ""), json.dumps(schema)),
    )
    conn.commit()
    conn.close()
    return schema_id


def list_discovered_schemas() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM discovered_schemas ORDER BY discovered_at DESC").fetchall()
    conn.close()
    return [
        {**json.loads(row["schema_json"]), "id": row["id"], "discovered_at": row["discovered_at"]}
        for row in rows
    ]


# --- Jobs ---

def create_job(job_type: str, metadata: dict | None = None) -> str:
    job_id = str(uuid.uuid4())[:8]
    conn = get_db()
    conn.execute(
        """INSERT INTO jobs (id, job_type, status, metadata_json) VALUES (?, ?, 'running', ?)""",
        (job_id, job_type, json.dumps(metadata or {})),
    )
    conn.commit()
    conn.close()
    return job_id


def update_job(job_id: str, status: str, result: Any = None, error: str | None = None) -> None:
    conn = get_db()
    conn.execute(
        """UPDATE jobs SET status = ?, completed_at = ?, result_json = ?, error = ? WHERE id = ?""",
        (status, _now(), json.dumps(result, default=str) if result else None, error, job_id),
    )
    conn.commit()
    conn.close()


def get_job(job_id: str) -> Optional[dict]:
    conn = get_db()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    if row:
        return {
            "id": row["id"],
            "job_type": row["job_type"],
            "status": row["status"],
            "created_at": row["created_at"],
            "completed_at": row["completed_at"],
            "result": json.loads(row["result_json"]) if row["result_json"] else None,
            "error": row["error"],
            "metadata": json.loads(row["metadata_json"]) if row["metadata_json"] else {},
        }
    return None


def list_jobs() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 50").fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "job_type": row["job_type"],
            "status": row["status"],
            "created_at": row["created_at"],
            "completed_at": row["completed_at"],
            "error": row["error"],
        }
        for row in rows
    ]


# --- Normalized Records ---

def save_normalized_records(records: list[dict], source_system: str, target_schema: str) -> int:
    conn = get_db()
    count = 0
    for rec in records:
        rec_id = rec.get("id") or str(uuid.uuid4())[:8]
        conn.execute(
            """INSERT OR REPLACE INTO normalized_records
               (id, source_system, target_schema, record_json, quality_score)
               VALUES (?, ?, ?, ?, ?)""",
            (rec_id, source_system, target_schema, json.dumps(rec, default=str), rec.get("quality_score")),
        )
        count += 1
    conn.commit()
    conn.close()
    return count
