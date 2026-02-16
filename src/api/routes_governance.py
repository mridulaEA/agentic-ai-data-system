"""API routes for governance: approvals, audit trail, schema versions, pattern library."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException

from src.persistence import repositories as repo

router = APIRouter(prefix="/governance", tags=["governance"])


# --- Mapping Approval / Rejection ---

@router.put("/mappings/{mapping_id}/approve")
def approve_mapping(mapping_id: str, payload: dict):
    approved_by = payload.get("approved_by")
    reason = payload.get("reason", "")
    if not approved_by:
        raise HTTPException(400, "'approved_by' is required")

    existing = repo.get_mapping(mapping_id)
    if not existing:
        raise HTTPException(404, f"Mapping '{mapping_id}' not found")

    success = repo.approve_mapping_with_audit(mapping_id, approved_by, reason)
    if not success:
        raise HTTPException(500, "Failed to approve mapping")

    return {"message": f"Mapping '{mapping_id}' approved", "approved_by": approved_by, "reason": reason}


@router.put("/mappings/{mapping_id}/reject")
def reject_mapping(mapping_id: str, payload: dict):
    rejected_by = payload.get("rejected_by")
    reason = payload.get("reason", "")
    if not rejected_by:
        raise HTTPException(400, "'rejected_by' is required")
    if not reason:
        raise HTTPException(400, "'reason' is required for rejection")

    existing = repo.get_mapping(mapping_id)
    if not existing:
        raise HTTPException(404, f"Mapping '{mapping_id}' not found")

    success = repo.reject_mapping(mapping_id, rejected_by, reason)
    if not success:
        raise HTTPException(500, "Failed to reject mapping")

    return {"message": f"Mapping '{mapping_id}' rejected", "rejected_by": rejected_by, "reason": reason}


# --- Audit Trail ---

@router.get("/mappings/{mapping_id}/audit")
def get_mapping_audit(mapping_id: str):
    trail = repo.get_audit_trail(mapping_id)
    return {"mapping_id": mapping_id, "audit_trail": trail}


@router.get("/audit")
def get_audit_log(entity_type: Optional[str] = None, limit: int = 100):
    entries = repo.list_audit_log(entity_type=entity_type, limit=limit)
    return {"audit_log": entries, "count": len(entries)}


# --- Pending / Expert Queues ---

@router.get("/mappings/pending")
def list_pending_mappings():
    mappings = repo.list_mappings_by_status("pending")
    return {"mappings": mappings, "count": len(mappings)}


@router.get("/mappings/needs-expert")
def list_expert_review_mappings():
    mappings = repo.list_mappings_by_status("needs_expert_review")
    return {"mappings": mappings, "count": len(mappings)}


# --- Schema Versions ---

@router.get("/schema-versions")
def list_schema_versions(system_name: Optional[str] = None):
    versions = repo.list_schema_versions(system_name=system_name)
    return {"schema_versions": versions, "count": len(versions)}


# --- Pattern Library ---

@router.get("/patterns")
def list_patterns():
    patterns = repo.list_patterns()
    return {"patterns": patterns, "count": len(patterns)}


@router.post("/patterns")
def create_pattern(payload: dict):
    source = payload.get("source_system")
    target = payload.get("target_schema")
    if not source or not target:
        raise HTTPException(400, "'source_system' and 'target_schema' are required")

    pattern_id = repo.save_pattern(payload)
    repo.log_audit("pattern_created", "pattern", pattern_id,
                   details={"source_system": source, "target_schema": target})
    return {"id": pattern_id, "message": "Pattern created"}
