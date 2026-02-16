"""Mapping engine with LLM + heuristic fallback."""
from __future__ import annotations

import json
import logging
import uuid
from typing import Any

from src.connectors.registry import get_connector_registry
from src.connectors.simulated import describe_schema
from src.llm.provider import get_llm
from src.mapping.heuristics import HEURISTIC_REGISTRY
from src.mapping.prompts import SYSTEM_PROMPT, USER_PROMPT
from src.mapping.target_schemas import TARGET_SCHEMAS, get_target_schema
from src.mapping.transformer import transform_row
from src.persistence import repositories as repo

logger = logging.getLogger(__name__)


class MappingEngine:
    """Generates and applies schema mappings using AI or heuristics."""

    def generate_mapping(self, source_system: str, target_schema_name: str) -> dict:
        """Generate a mapping from source_system to target_schema_name."""
        from src.governance.classifier import classify_mapping

        if target_schema_name not in TARGET_SCHEMAS:
            raise ValueError(f"Unknown target schema '{target_schema_name}'. Available: {list(TARGET_SCHEMAS.keys())}")

        llm = get_llm()

        # Try LLM first
        if llm.available:
            mapping = self._ai_mapping(source_system, target_schema_name)
            if mapping:
                mapping["id"] = str(uuid.uuid4())[:8]
                # Governance classification
                governance = classify_mapping(mapping)
                mapping.update(governance)
                # Auto-approve sets approved=True
                if governance.get("approval_status") == "auto_approved":
                    mapping["approved"] = True
                repo.save_mapping(mapping)
                # Audit trail
                repo.log_audit("mapping_generated", "mapping", mapping["id"],
                               details={"source": source_system, "target": target_schema_name,
                                        "confidence": mapping.get("confidence_score", 0),
                                        "governance_tier": governance.get("governance_tier")})
                if mapping.get("approved"):
                    repo.log_audit("mapping_auto_approved", "mapping", mapping["id"],
                                   details={"confidence": mapping.get("confidence_score", 0),
                                            "tier": governance.get("governance_tier")})
                return mapping

        # Fall back to heuristic
        mapping = self._heuristic_mapping(source_system, target_schema_name)
        mapping["id"] = str(uuid.uuid4())[:8]
        # Governance classification
        governance = classify_mapping(mapping)
        mapping.update(governance)
        if governance.get("approval_status") == "auto_approved":
            mapping["approved"] = True
        repo.save_mapping(mapping)
        repo.log_audit("mapping_generated", "mapping", mapping["id"],
                       details={"source": source_system, "target": target_schema_name,
                                "confidence": mapping.get("confidence_score", 0),
                                "governance_tier": governance.get("governance_tier"),
                                "method": "heuristic"})
        if mapping.get("approved"):
            repo.log_audit("mapping_auto_approved", "mapping", mapping["id"],
                           details={"confidence": mapping.get("confidence_score", 0),
                                    "tier": governance.get("governance_tier")})
        return mapping

    def _ai_mapping(self, source_system: str, target_schema_name: str) -> dict | None:
        from src.security.sanitizer import sanitize_schema_text, mask_pii_in_record

        try:
            source_desc = describe_schema(source_system)
        except KeyError:
            return None

        target_desc = json.dumps(TARGET_SCHEMAS[target_schema_name], indent=2)

        # Sanitize schema text before sending to LLM
        source_desc = sanitize_schema_text(source_desc)
        target_desc = sanitize_schema_text(target_desc)

        registry = get_connector_registry()
        connector = registry.get(source_system)
        if not connector:
            return None
        data = connector.fetch_data()
        # Mask PII in sample data before sending to LLM
        sample_record = mask_pii_in_record(data[0]) if data else {}
        sample = json.dumps(sample_record, indent=2, default=str)

        llm = get_llm()
        return llm.generate_json(
            SYSTEM_PROMPT,
            USER_PROMPT.format(
                source_schema=source_desc,
                target_schema=target_desc,
                sample_data=sample,
            ),
        )

    def _heuristic_mapping(self, source_system: str, target_schema_name: str) -> dict:
        key = (source_system.lower(), target_schema_name)
        factory = HEURISTIC_REGISTRY.get(key)
        if factory:
            return factory()
        return {
            "source_system": source_system,
            "target_schema": target_schema_name,
            "confidence_score": 0.0,
            "field_mappings": [],
            "unmapped_source_fields": [],
            "warnings": [f"No heuristic mapping for {source_system} -> {target_schema_name}. Set an API key to use AI mode."],
            "transformation_notes": "Mapping unavailable in heuristic mode.",
        }

    def apply_mapping(self, mapping_id: str, connector_override: str | None = None) -> list[dict]:
        """Apply a saved mapping to source data and return transformed records."""
        mapping = repo.get_mapping(mapping_id)
        if not mapping:
            raise ValueError(f"Mapping '{mapping_id}' not found")

        if connector_override:
            connector_name = connector_override
        else:
            source_system = mapping.get("source_system", "")
            connector_name = self._resolve_connector(source_system)

        registry = get_connector_registry()
        connector = registry.get(connector_name)
        if not connector:
            raise ValueError(f"Connector not found for '{connector_name}'")

        rows = connector.fetch_data()
        return [transform_row(row, mapping, connector_name) for row in rows]

    def _resolve_connector(self, source_system: str) -> str:
        """Map display system names back to connector keys."""
        name_map = {
            "sap erp (s/4hana)": "sap",
            "sap erp": "sap",
            "servicenow (itsm)": "servicenow",
            "servicenow": "servicenow",
            "snowflake data cloud": "snowflake",
            "snowflake": "snowflake",
            "salesforce crm": "salesforce",
            "salesforce": "salesforce",
        }
        key = source_system.lower().strip()
        if key in name_map:
            return name_map[key]
        registry = get_connector_registry()
        if registry.get(key):
            return key
        return key


_instance: MappingEngine | None = None


def get_mapping_engine() -> MappingEngine:
    global _instance
    if _instance is None:
        _instance = MappingEngine()
    return _instance
