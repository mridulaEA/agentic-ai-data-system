"""API routes for target and source schemas."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from src.mapping.target_schemas import TARGET_SCHEMAS, get_target_schema_names
from src.persistence import repositories as repo

router = APIRouter(prefix="/schemas", tags=["schemas"])


@router.get("/targets")
def list_target_schemas():
    return {
        "schemas": [
            {"name": name, "display_name": s["name"], "description": s["description"], "field_count": len(s["fields"])}
            for name, s in TARGET_SCHEMAS.items()
        ]
    }


@router.post("/targets")
def create_target_schema(payload: dict):
    name = payload.get("name")
    if not name:
        raise HTTPException(400, "'name' is required")
    if name in TARGET_SCHEMAS:
        raise HTTPException(409, f"Schema '{name}' already exists")
    TARGET_SCHEMAS[name] = {
        "name": payload.get("display_name", name),
        "description": payload.get("description", ""),
        "fields": payload.get("fields", {}),
    }
    return {"message": f"Target schema '{name}' created", "schema": TARGET_SCHEMAS[name]}


@router.get("/sources")
def list_source_schemas():
    return {"schemas": repo.list_discovered_schemas()}
