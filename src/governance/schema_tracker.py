"""Schema change detection: hash comparison and field diff."""
from __future__ import annotations

import hashlib
import json
import logging

from src.persistence import repositories as repo

logger = logging.getLogger(__name__)


def compute_schema_hash(schema: dict) -> str:
    """SHA-256 of sorted canonical field JSON (first 16 chars)."""
    fields = schema.get("fields", {})
    canonical = json.dumps(fields, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def detect_changes(current_fields: dict, previous_fields: dict) -> dict:
    """Compare field sets and find added, removed, and type-changed fields."""
    current_names = set(current_fields.keys())
    previous_names = set(previous_fields.keys())

    added = sorted(current_names - previous_names)
    removed = sorted(previous_names - current_names)

    type_changed = []
    for name in current_names & previous_names:
        curr_type = _extract_type(current_fields[name])
        prev_type = _extract_type(previous_fields[name])
        if curr_type != prev_type:
            type_changed.append({
                "field": name,
                "old_type": prev_type,
                "new_type": curr_type,
            })

    return {
        "added": added,
        "removed": removed,
        "type_changed": type_changed,
        "has_changes": bool(added or removed or type_changed),
    }


def _extract_type(field_info) -> str:
    """Extract type string from field info (dict or string)."""
    if isinstance(field_info, dict):
        return field_info.get("type", "unknown")
    return str(field_info)


def track_schema(system_name: str, table_name: str, schema: dict) -> dict:
    """Compare schema hash with latest stored version. Save new version if changed."""
    current_hash = compute_schema_hash(schema)
    fields = schema.get("fields", {})
    fields_json = json.dumps(fields, sort_keys=True)

    latest = repo.get_latest_schema_version(system_name, table_name)

    if latest is None:
        # First time seeing this schema
        version_number = 1
        version_id = repo.save_schema_version(
            system_name, table_name, version_number,
            current_hash, fields_json, json.dumps({}),
        )
        repo.log_audit("schema_discovered", "schema", f"{system_name}/{table_name}",
                       details={"version": version_number, "field_count": len(fields)})
        logger.info("New schema tracked: %s/%s v%d (%d fields)", system_name, table_name, version_number, len(fields))
        return {
            "is_new": True,
            "has_changes": False,
            "changes": {},
            "version_number": version_number,
            "schema_hash": current_hash,
            "version_id": version_id,
        }

    if current_hash == latest["schema_hash"]:
        # No changes
        return {
            "is_new": False,
            "has_changes": False,
            "changes": {},
            "version_number": latest["version_number"],
            "schema_hash": current_hash,
            "version_id": latest["id"],
        }

    # Schema changed - compute diff
    previous_fields = json.loads(latest["fields_json"])
    changes = detect_changes(fields, previous_fields)
    version_number = latest["version_number"] + 1

    version_id = repo.save_schema_version(
        system_name, table_name, version_number,
        current_hash, fields_json, json.dumps(changes),
    )

    repo.log_audit("schema_change_detected", "schema", f"{system_name}/{table_name}",
                   details={
                       "version": version_number,
                       "previous_version": latest["version_number"],
                       "added_fields": changes.get("added", []),
                       "removed_fields": changes.get("removed", []),
                       "type_changes": len(changes.get("type_changed", [])),
                   })

    logger.info(
        "Schema change detected: %s/%s v%d -> v%d (added=%d, removed=%d, changed=%d)",
        system_name, table_name, latest["version_number"], version_number,
        len(changes.get("added", [])), len(changes.get("removed", [])),
        len(changes.get("type_changed", [])),
    )

    return {
        "is_new": False,
        "has_changes": True,
        "changes": changes,
        "version_number": version_number,
        "schema_hash": current_hash,
        "version_id": version_id,
    }
