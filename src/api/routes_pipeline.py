"""API route for end-to-end pipeline execution."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Request

from src.connectors.registry import get_connector_registry
from src.mapping.engine import get_mapping_engine
from src.mapping.target_schemas import TARGET_SCHEMAS
from src.persistence import repositories as repo
from src.quality.validator import validate_records

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.post("/run")
def run_pipeline(payload: dict, request: Request):
    """End-to-end: discover -> map -> transform -> validate -> index."""
    connector_name = payload.get("connector", "")
    target_schema = payload.get("target_schema", "")

    if not connector_name or not target_schema:
        raise HTTPException(400, "Both 'connector' and 'target_schema' are required")
    if target_schema not in TARGET_SCHEMAS:
        raise HTTPException(400, f"Unknown target schema: {target_schema}")

    registry = get_connector_registry()
    connector = registry.get(connector_name)
    if not connector:
        raise HTTPException(404, f"Connector '{connector_name}' not found")

    job_id = repo.create_job("pipeline", {"connector": connector_name, "target_schema": target_schema})

    try:
        from src.governance.schema_tracker import track_schema

        # Step 1: Discover schema
        schema = connector.discover_schema()
        table_name = schema.get("table", "")
        version_info = track_schema(connector_name, table_name, schema)
        logger.info("Pipeline step 1: Discovered schema for %s (%d fields, v%d)",
                     connector_name, len(schema.get("fields", {})), version_info.get("version_number", 1))

        # Step 2: Generate mapping
        engine = get_mapping_engine()
        mapping = engine.generate_mapping(connector_name, target_schema)
        mapping_id = mapping.get("id", "")
        logger.info("Pipeline step 2: Generated mapping %s (confidence: %.2f)", mapping_id, mapping.get("confidence_score", 0))

        # Governance checkpoint: if mapping needs approval, hold the pipeline
        approval_status = mapping.get("approval_status", "pending")
        if approval_status in ("pending", "needs_expert_review"):
            repo.log_audit("pipeline_governance_hold", "pipeline", job_id,
                           details={"mapping_id": mapping_id, "approval_status": approval_status,
                                    "governance_tier": mapping.get("governance_tier"),
                                    "confidence": mapping.get("confidence_score", 0)})

            hold_result = {
                "job_id": job_id,
                "status": "governance_hold",
                "connector": connector_name,
                "target_schema": target_schema,
                "mapping_id": mapping_id,
                "mapping_confidence": mapping.get("confidence_score", 0),
                "governance": {
                    "tier": mapping.get("governance_tier"),
                    "risk_level": mapping.get("risk_level"),
                    "approval_status": approval_status,
                    "confidence_route": mapping.get("confidence_route"),
                },
                "message": f"Pipeline paused: mapping requires {'expert review' if approval_status == 'needs_expert_review' else 'approval'}",
                "steps": [
                    {"step": "discover", "status": "completed",
                     "detail": f"{len(schema.get('fields', {}))} fields discovered (v{version_info.get('version_number', 1)})"},
                    {"step": "map", "status": "completed",
                     "detail": f"Mapping {mapping_id} (confidence: {mapping.get('confidence_score', 0):.2f})"},
                    {"step": "governance", "status": "hold",
                     "detail": f"Tier {mapping.get('governance_tier', 'tier_1').split('_')[1]} - {approval_status.replace('_', ' ')}"},
                    {"step": "transform", "status": "pending", "detail": "Awaiting governance approval"},
                    {"step": "validate", "status": "pending", "detail": "Awaiting governance approval"},
                    {"step": "index", "status": "pending", "detail": "Awaiting governance approval"},
                ],
            }
            repo.update_job(job_id, "governance_hold", result=hold_result)
            return hold_result

        # Step 3: Apply mapping (transform data)
        records = engine.apply_mapping(mapping_id, connector_override=connector_name)
        logger.info("Pipeline step 3: Transformed %d records", len(records))

        # Step 4: Validate quality
        quality_report = validate_records(records, target_schema)
        logger.info("Pipeline step 4: Quality score %.3f", quality_report.quality_score)

        # Step 5: Index into knowledge base
        indexer = request.app.state.indexer
        indexed = indexer.index_records(records, target_schema, connector_name)
        logger.info("Pipeline step 5: Indexed %d records", indexed)

        result = {
            "job_id": job_id,
            "status": "completed",
            "connector": connector_name,
            "target_schema": target_schema,
            "mapping_id": mapping_id,
            "mapping_confidence": mapping.get("confidence_score", 0),
            "records_transformed": len(records),
            "records_indexed": indexed,
            "quality_score": quality_report.quality_score,
            "quality_issues": len(quality_report.issues),
            "governance": {
                "tier": mapping.get("governance_tier"),
                "risk_level": mapping.get("risk_level"),
                "approval_status": mapping.get("approval_status"),
                "confidence_route": mapping.get("confidence_route"),
            },
            "sample_records": records[:3],
            "steps": [
                {"step": "discover", "status": "completed",
                 "detail": f"{len(schema.get('fields', {}))} fields discovered (v{version_info.get('version_number', 1)})"},
                {"step": "map", "status": "completed",
                 "detail": f"Mapping {mapping_id} (confidence: {mapping.get('confidence_score', 0):.2f})"},
                {"step": "governance", "status": "completed",
                 "detail": f"Auto-approved (Tier {mapping.get('governance_tier', 'tier_1').split('_')[1]})"},
                {"step": "transform", "status": "completed", "detail": f"{len(records)} records transformed"},
                {"step": "validate", "status": "completed", "detail": f"Quality: {quality_report.quality_score:.3f} ({len(quality_report.issues)} issues)"},
                {"step": "index", "status": "completed", "detail": f"{indexed} records indexed into knowledge base"},
            ],
        }

        repo.update_job(job_id, "completed", result=result)
        return result

    except Exception as e:
        logger.error("Pipeline failed: %s", e)
        repo.update_job(job_id, "failed", error=str(e))
        raise HTTPException(500, f"Pipeline failed: {e}")
