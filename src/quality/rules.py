"""Data quality validation rules."""
from __future__ import annotations

from typing import Any

from src.models.quality import ValidationIssue


def check_completeness(records: list[dict], required_fields: list[str]) -> list[ValidationIssue]:
    """Check that required fields are present and non-empty."""
    issues = []
    for idx, rec in enumerate(records):
        for field in required_fields:
            value = _get_nested(rec, field)
            if value is None or value == "":
                issues.append(ValidationIssue(
                    field=field, issue_type="missing",
                    severity="ERROR", message=f"Required field '{field}' is missing or empty",
                    record_index=idx,
                ))
    return issues


def check_types(records: list[dict], field_types: dict[str, str]) -> list[ValidationIssue]:
    """Check that field values match expected types."""
    issues = []
    for idx, rec in enumerate(records):
        for field, expected_type in field_types.items():
            value = _get_nested(rec, field)
            if value is None:
                continue
            if expected_type == "string" and not isinstance(value, str):
                issues.append(ValidationIssue(
                    field=field, issue_type="type_mismatch",
                    severity="WARNING", message=f"Expected string, got {type(value).__name__}",
                    record_index=idx,
                ))
            elif expected_type == "number" and not isinstance(value, (int, float)):
                issues.append(ValidationIssue(
                    field=field, issue_type="type_mismatch",
                    severity="WARNING", message=f"Expected number, got {type(value).__name__}",
                    record_index=idx,
                ))
    return issues


def check_ranges(records: list[dict], range_rules: dict[str, dict]) -> list[ValidationIssue]:
    """Check that numeric values fall within expected ranges."""
    issues = []
    for idx, rec in enumerate(records):
        for field, rule in range_rules.items():
            value = _get_nested(rec, field)
            if value is None or not isinstance(value, (int, float)):
                continue
            if "min" in rule and value < rule["min"]:
                issues.append(ValidationIssue(
                    field=field, issue_type="out_of_range",
                    severity="WARNING", message=f"Value {value} below minimum {rule['min']}",
                    record_index=idx,
                ))
            if "max" in rule and value > rule["max"]:
                issues.append(ValidationIssue(
                    field=field, issue_type="out_of_range",
                    severity="WARNING", message=f"Value {value} above maximum {rule['max']}",
                    record_index=idx,
                ))
    return issues


def check_enums(records: list[dict], enum_rules: dict[str, list[str]]) -> list[ValidationIssue]:
    """Check that values match allowed enum values."""
    issues = []
    for idx, rec in enumerate(records):
        for field, allowed in enum_rules.items():
            value = _get_nested(rec, field)
            if value is None:
                continue
            if str(value).upper() not in [a.upper() for a in allowed]:
                issues.append(ValidationIssue(
                    field=field, issue_type="invalid_enum",
                    severity="WARNING", message=f"Value '{value}' not in allowed values: {allowed}",
                    record_index=idx,
                ))
    return issues


def _get_nested(obj: dict, dot_path: str) -> Any:
    """Get a nested value using dot-path notation."""
    parts = dot_path.split(".")
    for part in parts:
        if isinstance(obj, dict):
            obj = obj.get(part)
        else:
            return None
    return obj
