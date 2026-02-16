"""API routes for data quality validation."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from src.quality.validator import validate_records

router = APIRouter(prefix="/quality", tags=["quality"])


@router.post("/validate")
def validate(payload: dict):
    records = payload.get("records", [])
    target_schema = payload.get("target_schema", "")

    if not records:
        raise HTTPException(400, "'records' list is required")
    if not target_schema:
        raise HTTPException(400, "'target_schema' is required")

    report = validate_records(records, target_schema)
    return report.model_dump()
