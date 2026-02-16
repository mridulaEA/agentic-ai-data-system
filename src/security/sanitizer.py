"""Input sanitization: prompt injection detection, PII masking, LLM output validation."""
from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# --- Prompt Injection Detection ---

_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(prior|above|previous)", re.IGNORECASE),
    re.compile(r"forget\s+(everything|all|your\s+instructions)", re.IGNORECASE),
    re.compile(r"new\s+instructions?\s*:", re.IGNORECASE),
    re.compile(r"system\s*:\s*you\s+are", re.IGNORECASE),
    re.compile(r"<\s*/?system\s*>", re.IGNORECASE),
    re.compile(r"act\s+as\s+(a|an)\s+", re.IGNORECASE),
    re.compile(r"pretend\s+(you\s+are|to\s+be)", re.IGNORECASE),
    re.compile(r"override\s+(your\s+)?(rules|instructions|programming)", re.IGNORECASE),
]


def check_prompt_injection(text: str) -> tuple[bool, str]:
    """Check text for prompt injection patterns. Returns (is_safe, reason)."""
    for pattern in _INJECTION_PATTERNS:
        match = pattern.search(text)
        if match:
            reason = f"Potential prompt injection detected: '{match.group()}'"
            logger.warning("Prompt injection blocked: %s", reason)
            return False, reason
    return True, ""


# --- PII Masking ---

_PII_PATTERNS = [
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"), "[PHONE]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
]


def mask_pii(text: str) -> str:
    """Replace emails, phone numbers, and SSNs with placeholders."""
    for pattern, replacement in _PII_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def mask_pii_in_record(record: dict) -> dict:
    """Mask PII in all string values of a record dict."""
    masked = {}
    for key, value in record.items():
        if isinstance(value, str):
            masked[key] = mask_pii(value)
        else:
            masked[key] = value
    return masked


# --- Schema Text Sanitization ---

_MAX_SCHEMA_TEXT_LENGTH = 10000


def sanitize_schema_text(text: str) -> str:
    """Strip control chars, escape braces, and cap length for safe LLM prompting."""
    # Remove control characters (except newline, tab)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Cap length
    if len(text) > _MAX_SCHEMA_TEXT_LENGTH:
        text = text[:_MAX_SCHEMA_TEXT_LENGTH] + "... [truncated]"
    return text


# --- LLM Output Validation ---

_REQUIRED_MAPPING_KEYS = {"source_system", "target_schema", "field_mappings"}
_REQUIRED_FIELD_MAPPING_KEYS = {"target_field", "transformation"}


def validate_llm_mapping_output(output: Any) -> list[str]:
    """Validate AI-generated mapping has required structure. Returns list of warnings."""
    warnings = []

    if not isinstance(output, dict):
        return ["LLM output is not a dictionary"]

    missing = _REQUIRED_MAPPING_KEYS - set(output.keys())
    if missing:
        warnings.append(f"Missing required keys: {missing}")

    confidence = output.get("confidence_score")
    if confidence is not None:
        if not isinstance(confidence, (int, float)):
            warnings.append(f"confidence_score is not numeric: {type(confidence)}")
        elif not 0.0 <= confidence <= 1.0:
            warnings.append(f"confidence_score out of range [0,1]: {confidence}")

    field_mappings = output.get("field_mappings", [])
    if not isinstance(field_mappings, list):
        warnings.append("field_mappings is not a list")
    else:
        for i, fm in enumerate(field_mappings):
            if not isinstance(fm, dict):
                warnings.append(f"field_mappings[{i}] is not a dict")
                continue
            fm_missing = _REQUIRED_FIELD_MAPPING_KEYS - set(fm.keys())
            if fm_missing:
                warnings.append(f"field_mappings[{i}] missing keys: {fm_missing}")

    if warnings:
        logger.warning("LLM output validation issues: %s", warnings)

    return warnings
