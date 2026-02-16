"""API routes for connectors and schema discovery."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from src.connectors.registry import get_connector_registry
from src.connectors.json_upload import JSONUploadConnector
from src.persistence import repositories as repo

router = APIRouter(prefix="/connectors", tags=["connectors"])


@router.get("")
def list_connectors():
    registry = get_connector_registry()
    return {"connectors": registry.list_all()}


@router.post("/{name}/discover")
def discover_schema(name: str):
    from src.governance.schema_tracker import track_schema

    registry = get_connector_registry()
    connector = registry.get(name)
    if not connector:
        raise HTTPException(404, f"Connector '{name}' not found")
    schema = connector.discover_schema()
    schema_id = repo.save_discovered_schema(name, schema)

    # Track schema version
    table_name = schema.get("table", "")
    version_info = track_schema(name, table_name, schema)

    return {
        "id": schema_id,
        "system": schema.get("system", name),
        "table": table_name,
        "description": schema.get("description", ""),
        "field_count": len(schema.get("fields", {})),
        "fields": schema.get("fields", {}),
        "version_info": version_info,
    }


@router.post("/upload")
def upload_json(payload: dict):
    schema = payload.get("schema", {})
    data = payload.get("data", [])
    name = payload.get("name", "json_upload")

    if not schema or not data:
        raise HTTPException(400, "Both 'schema' and 'data' fields are required")

    connector = JSONUploadConnector(schema=schema, data=data, connector_name=name)
    registry = get_connector_registry()
    registry.register(connector)

    return {"message": f"Connector '{name}' registered", "record_count": len(data)}
