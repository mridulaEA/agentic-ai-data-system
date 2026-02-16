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
           (id, source_system, source_table, target_schema, confidence_score, mapping_json, approved, updated_at,
            governance_tier, risk_level, approval_status, confidence_route, approved_by, rejection_reason, version, pattern_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            mapping_id,
            mapping.get("source_system", ""),
            mapping.get("source_table", ""),
            mapping.get("target_schema", ""),
            mapping.get("confidence_score", 0.0),
            json.dumps(mapping),
            1 if mapping.get("approved") else 0,
            _now(),
            mapping.get("governance_tier", "tier_1"),
            mapping.get("risk_level", "low"),
            mapping.get("approval_status", "pending"),
            mapping.get("confidence_route", "standard"),
            mapping.get("approved_by"),
            mapping.get("rejection_reason"),
            mapping.get("version", 1),
            mapping.get("pattern_id"),
        ),
    )
    conn.commit()
    conn.close()
    return mapping_id


def _enrich_mapping_from_row(row) -> dict:
    """Extract mapping from row and merge governance fields."""
    result = json.loads(row["mapping_json"])
    result["id"] = row["id"]
    result["approved"] = bool(row["approved"])
    for col in ("governance_tier", "risk_level", "approval_status", "confidence_route",
                "approved_by", "rejection_reason", "version", "pattern_id"):
        try:
            result[col] = row[col]
        except (IndexError, KeyError):
            pass
    return result


def get_mapping(mapping_id: str) -> Optional[dict]:
    conn = get_db()
    row = conn.execute("SELECT * FROM schema_mappings WHERE id = ?", (mapping_id,)).fetchone()
    conn.close()
    if row:
        return _enrich_mapping_from_row(row)
    return None


def list_mappings() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM schema_mappings ORDER BY created_at DESC").fetchall()
    conn.close()
    return [_enrich_mapping_from_row(row) for row in rows]


def approve_mapping(mapping_id: str) -> bool:
    conn = get_db()
    cur = conn.execute(
        "UPDATE schema_mappings SET approved = 1, approval_status = 'approved', updated_at = ? WHERE id = ?",
        (_now(), mapping_id),
    )
    conn.commit()
    conn.close()
    return cur.rowcount > 0


def update_mapping_governance(mapping_id: str, governance: dict) -> bool:
    conn = get_db()
    sets = []
    vals = []
    for col in ("governance_tier", "risk_level", "approval_status", "confidence_route",
                "approved_by", "rejection_reason", "version", "pattern_id"):
        if col in governance:
            sets.append(f"{col} = ?")
            vals.append(governance[col])
    if "approved" in governance:
        sets.append("approved = ?")
        vals.append(1 if governance["approved"] else 0)
    if not sets:
        conn.close()
        return False
    sets.append("updated_at = ?")
    vals.append(_now())
    vals.append(mapping_id)
    cur = conn.execute(f"UPDATE schema_mappings SET {', '.join(sets)} WHERE id = ?", vals)
    conn.commit()
    conn.close()
    return cur.rowcount > 0


def approve_mapping_with_audit(mapping_id: str, approved_by: str, reason: str) -> bool:
    success = update_mapping_governance(mapping_id, {
        "approved": True,
        "approval_status": "approved",
        "approved_by": approved_by,
    })
    if success:
        log_audit("mapping_approved", "mapping", mapping_id, actor=approved_by,
                  details={"reason": reason})
    return success


def reject_mapping(mapping_id: str, rejected_by: str, reason: str) -> bool:
    success = update_mapping_governance(mapping_id, {
        "approved": False,
        "approval_status": "rejected",
        "rejection_reason": reason,
    })
    if success:
        log_audit("mapping_rejected", "mapping", mapping_id, actor=rejected_by,
                  details={"reason": reason})
    return success


def list_mappings_by_status(status: str) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM schema_mappings WHERE approval_status = ? ORDER BY created_at DESC",
        (status,),
    ).fetchall()
    conn.close()
    return [_enrich_mapping_from_row(row) for row in rows]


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


# --- Audit Log ---

def log_audit(action: str, entity_type: str, entity_id: str, actor: str = "system", details: dict | None = None) -> str:
    audit_id = str(uuid.uuid4())[:8]
    conn = get_db()
    conn.execute(
        "INSERT INTO audit_log (id, action, entity_type, entity_id, actor, details_json) VALUES (?, ?, ?, ?, ?, ?)",
        (audit_id, action, entity_type, entity_id, actor, json.dumps(details or {})),
    )
    conn.commit()
    conn.close()
    return audit_id


def list_audit_log(entity_type: str | None = None, limit: int = 100) -> list[dict]:
    conn = get_db()
    if entity_type:
        rows = conn.execute(
            "SELECT * FROM audit_log WHERE entity_type = ? ORDER BY created_at DESC LIMIT ?",
            (entity_type, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "action": row["action"],
            "entity_type": row["entity_type"],
            "entity_id": row["entity_id"],
            "actor": row["actor"],
            "details": json.loads(row["details_json"]) if row["details_json"] else {},
            "timestamp": row["created_at"],
        }
        for row in rows
    ]


def get_audit_trail(entity_id: str) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM audit_log WHERE entity_id = ? ORDER BY created_at ASC",
        (entity_id,),
    ).fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "action": row["action"],
            "entity_type": row["entity_type"],
            "entity_id": row["entity_id"],
            "actor": row["actor"],
            "details": json.loads(row["details_json"]) if row["details_json"] else {},
            "timestamp": row["created_at"],
        }
        for row in rows
    ]


# --- Schema Versions ---

def save_schema_version(system_name: str, table_name: str, version_number: int,
                        schema_hash: str, fields_json: str, changes_json: str = "{}") -> str:
    version_id = str(uuid.uuid4())[:8]
    conn = get_db()
    conn.execute(
        """INSERT INTO schema_versions (id, system_name, table_name, version_number, schema_hash, fields_json, changes_json)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (version_id, system_name, table_name, version_number, schema_hash, fields_json, changes_json),
    )
    conn.commit()
    conn.close()
    return version_id


def get_latest_schema_version(system_name: str, table_name: str = "") -> Optional[dict]:
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM schema_versions WHERE system_name = ? AND table_name = ? ORDER BY version_number DESC LIMIT 1",
        (system_name, table_name),
    ).fetchone()
    conn.close()
    if row:
        return {
            "id": row["id"],
            "system_name": row["system_name"],
            "table_name": row["table_name"],
            "version_number": row["version_number"],
            "schema_hash": row["schema_hash"],
            "fields_json": row["fields_json"],
            "changes_json": row["changes_json"],
            "created_at": row["created_at"],
        }
    return None


def list_schema_versions(system_name: str | None = None) -> list[dict]:
    conn = get_db()
    if system_name:
        rows = conn.execute(
            "SELECT * FROM schema_versions WHERE system_name = ? ORDER BY created_at DESC",
            (system_name,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM schema_versions ORDER BY created_at DESC").fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "system_name": row["system_name"],
            "table_name": row["table_name"],
            "version_number": row["version_number"],
            "schema_hash": row["schema_hash"],
            "changes_json": row["changes_json"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


# --- Pattern Library ---

def get_pattern(source_system: str, target_schema: str) -> Optional[dict]:
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM pattern_library WHERE source_system = ? AND target_schema = ?",
        (source_system, target_schema),
    ).fetchone()
    conn.close()
    if row:
        return {
            "id": row["id"],
            "source_system": row["source_system"],
            "target_schema": row["target_schema"],
            "governance_tier": row["governance_tier"],
            "risk_level": row["risk_level"],
            "confidence_threshold": row["confidence_threshold"],
            "description": row["description"],
            "created_at": row["created_at"],
        }
    return None


def save_pattern(pattern: dict) -> str:
    pattern_id = pattern.get("id") or str(uuid.uuid4())[:8]
    conn = get_db()
    conn.execute(
        """INSERT OR REPLACE INTO pattern_library
           (id, source_system, target_schema, governance_tier, risk_level, confidence_threshold, description)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            pattern_id,
            pattern["source_system"],
            pattern["target_schema"],
            pattern.get("governance_tier", "tier_1"),
            pattern.get("risk_level", "low"),
            pattern.get("confidence_threshold", 0.90),
            pattern.get("description", ""),
        ),
    )
    conn.commit()
    conn.close()
    return pattern_id


def list_patterns() -> list[dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM pattern_library ORDER BY created_at DESC").fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "source_system": row["source_system"],
            "target_schema": row["target_schema"],
            "governance_tier": row["governance_tier"],
            "risk_level": row["risk_level"],
            "confidence_threshold": row["confidence_threshold"],
            "description": row["description"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def seed_default_patterns() -> None:
    defaults = [
        {"source_system": "sap", "target_schema": "unified_customer",
         "governance_tier": "tier_1", "risk_level": "low", "confidence_threshold": 0.90,
         "description": "SAP ERP customer data to unified customer schema"},
        {"source_system": "snowflake", "target_schema": "unified_customer",
         "governance_tier": "tier_1", "risk_level": "low", "confidence_threshold": 0.90,
         "description": "Snowflake customer data to unified customer schema"},
        {"source_system": "salesforce", "target_schema": "unified_customer",
         "governance_tier": "tier_1", "risk_level": "low", "confidence_threshold": 0.90,
         "description": "Salesforce CRM to unified customer schema"},
        {"source_system": "servicenow", "target_schema": "unified_incident",
         "governance_tier": "tier_1", "risk_level": "low", "confidence_threshold": 0.90,
         "description": "ServiceNow ITSM to unified incident schema"},
        {"source_system": "sap_payments", "target_schema": "unified_payment",
         "governance_tier": "tier_2", "risk_level": "medium", "confidence_threshold": 0.95,
         "description": "SAP payment data to unified payment schema (sensitive)"},
    ]
    for pattern in defaults:
        existing = get_pattern(pattern["source_system"], pattern["target_schema"])
        if not existing:
            save_pattern(pattern)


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
