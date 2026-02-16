"""Data quality validator combining rule-based and optional AI semantic checks."""
from __future__ import annotations

import logging
from typing import Any

from src.mapping.target_schemas import TARGET_SCHEMAS
from src.models.quality import QualityReport, ValidationIssue
from src.quality.rules import check_completeness, check_types, check_ranges, check_enums, _get_nested

logger = logging.getLogger(__name__)

# Schema-specific validation config
_VALIDATION_CONFIG: dict[str, dict] = {
    "unified_customer": {
        "required_fields": ["customer_id", "display_name", "source_system"],
        "field_types": {
            "customer_id": "string", "display_name": "string", "email": "string",
            "phone": "string", "industry": "string", "status": "string",
        },
        "enums": {
            "status": ["ACTIVE", "INACTIVE", "BLOCKED", "DELETED"],
        },
    },
    "unified_incident": {
        "required_fields": ["incident_id", "title", "severity", "status"],
        "field_types": {
            "incident_id": "string", "title": "string", "severity": "string", "status": "string",
        },
        "enums": {
            "severity": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            "status": ["OPEN", "IN_PROGRESS", "ON_HOLD", "RESOLVED", "CLOSED"],
        },
    },
    "unified_payment": {
        "required_fields": ["payment_id", "payment_type", "amount", "currency", "receiver"],
        "field_types": {
            "payment_id": "string", "payment_type": "string", "amount": "number",
            "currency": "string", "receiver": "string",
        },
        "enums": {
            "payment_type": ["ACH", "WIRE", "CHECK"],
            "status": ["PROPOSED", "EXECUTED", "CLEARED", "REJECTED"],
        },
        "ranges": {
            "amount": {"min": 0},
        },
    },
}


def validate_records(records: list[dict], target_schema: str) -> QualityReport:
    """Run all validation rules against a set of records."""
    config = _VALIDATION_CONFIG.get(target_schema, {})
    all_issues: list[ValidationIssue] = []

    # Rule-based checks
    if config.get("required_fields"):
        all_issues.extend(check_completeness(records, config["required_fields"]))
    if config.get("field_types"):
        all_issues.extend(check_types(records, config["field_types"]))
    if config.get("ranges"):
        all_issues.extend(check_ranges(records, config["ranges"]))
    if config.get("enums"):
        all_issues.extend(check_enums(records, config["enums"]))

    # Calculate field completeness
    schema_def = TARGET_SCHEMAS.get(target_schema, {})
    fields = list(schema_def.get("fields", {}).keys())
    field_completeness = {}
    for field in fields:
        filled = sum(1 for r in records if _get_nested(r, field) not in (None, "", {}))
        field_completeness[field] = filled / max(len(records), 1)

    # Calculate quality score
    error_count = sum(1 for i in all_issues if i.severity == "ERROR")
    warning_count = sum(1 for i in all_issues if i.severity == "WARNING")
    total_checks = max(len(records) * len(fields), 1)
    quality_score = max(0, 1.0 - (error_count * 0.1 + warning_count * 0.02) / max(total_checks / len(fields), 1))
    quality_score = round(min(1.0, quality_score), 3)

    valid_records = len(records) - len(set(i.record_index for i in all_issues if i.severity == "ERROR"))

    summary_parts = [f"{len(records)} records validated against {target_schema}"]
    if error_count:
        summary_parts.append(f"{error_count} errors")
    if warning_count:
        summary_parts.append(f"{warning_count} warnings")
    summary_parts.append(f"Quality score: {quality_score}")

    return QualityReport(
        total_records=len(records),
        valid_records=valid_records,
        quality_score=quality_score,
        issues=all_issues,
        field_completeness=field_completeness,
        summary=". ".join(summary_parts),
    )
