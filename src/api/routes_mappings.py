"""API routes for mapping generation, approval, and application."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException

from src.mapping.engine import get_mapping_engine
from src.persistence import repositories as repo

router = APIRouter(prefix="/mappings", tags=["mappings"])


@router.post("/generate")
def generate_mapping(payload: dict):
    source = payload.get("source_system")
    target = payload.get("target_schema")
    if not source or not target:
        raise HTTPException(400, "Both 'source_system' and 'target_schema' are required")

    engine = get_mapping_engine()
    try:
        mapping = engine.generate_mapping(source, target)
    except ValueError as e:
        raise HTTPException(400, str(e))

    return mapping


@router.get("")
def list_mappings():
    return {"mappings": repo.list_mappings()}


@router.get("/{mapping_id}")
def get_mapping(mapping_id: str):
    mapping = repo.get_mapping(mapping_id)
    if not mapping:
        raise HTTPException(404, f"Mapping '{mapping_id}' not found")
    return mapping


@router.put("/{mapping_id}/approve")
def approve_mapping(mapping_id: str, payload: Optional[dict] = None):
    if payload and payload.get("approved_by"):
        success = repo.approve_mapping_with_audit(
            mapping_id, payload["approved_by"], payload.get("reason", ""))
    else:
        success = repo.approve_mapping(mapping_id)
    if not success:
        raise HTTPException(404, f"Mapping '{mapping_id}' not found")
    return {"message": f"Mapping '{mapping_id}' approved", "approved": True}


@router.post("/{mapping_id}/apply")
def apply_mapping(mapping_id: str):
    engine = get_mapping_engine()
    try:
        records = engine.apply_mapping(mapping_id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"record_count": len(records), "records": records}
