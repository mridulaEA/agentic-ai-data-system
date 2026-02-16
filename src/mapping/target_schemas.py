"""Target schemas for unified data models."""
from __future__ import annotations

TARGET_SCHEMAS: dict[str, dict] = {
    "unified_customer": {
        "name": "Unified Customer Record",
        "description": (
            "A standardised customer record for a Customer Data Platform "
            "(CDP). All customer data from any source system should map "
            "to this schema."
        ),
        "fields": {
            "customer_id":      {"type": "string",   "description": "Unique identifier (prefixed with source system)"},
            "display_name":     {"type": "string",   "description": "Full display name of the customer / company"},
            "email":            {"type": "string",   "description": "Primary email address"},
            "phone":            {"type": "string",   "description": "Primary phone (E.164 format preferred)"},
            "address": {
                "type": "object",
                "description": "Structured address",
                "properties": {
                    "street":      {"type": "string"},
                    "city":        {"type": "string"},
                    "state":       {"type": "string"},
                    "postal_code": {"type": "string"},
                    "country":     {"type": "string", "description": "ISO 3166-1 alpha-2"},
                },
            },
            "industry":         {"type": "string",   "description": "Industry vertical (human-readable)"},
            "status":           {"type": "string",   "description": "ACTIVE, INACTIVE, BLOCKED, or DELETED"},
            "source_system":    {"type": "string",   "description": "Name of the originating system"},
            "source_record_id": {"type": "string",   "description": "Original record ID in source system"},
            "created_at":       {"type": "datetime", "description": "ISO 8601 creation timestamp"},
            "updated_at":       {"type": "datetime", "description": "ISO 8601 last-update timestamp"},
            "metadata":         {"type": "object",   "description": "Additional source-specific fields"},
        },
    },
    "unified_incident": {
        "name": "Unified Incident Record",
        "description": "Standardised incident record for cross-platform ITSM reporting.",
        "fields": {
            "incident_id":     {"type": "string",   "description": "Unique identifier (source-prefixed)"},
            "title":           {"type": "string",   "description": "Brief title / summary"},
            "description":     {"type": "string",   "description": "Detailed description"},
            "severity":        {"type": "string",   "description": "CRITICAL, HIGH, MEDIUM, LOW"},
            "status":          {"type": "string",   "description": "OPEN, IN_PROGRESS, ON_HOLD, RESOLVED, CLOSED"},
            "category":        {"type": "string",   "description": "Incident category"},
            "assigned_team":   {"type": "string",   "description": "Responsible team"},
            "assigned_person": {"type": "string",   "description": "Individual assignee (nullable)"},
            "reporter":        {"type": "string",   "description": "Person who reported the incident"},
            "opened_at":       {"type": "datetime", "description": "ISO 8601 open timestamp"},
            "resolved_at":     {"type": "datetime", "description": "ISO 8601 resolution timestamp (nullable)"},
            "source_system":   {"type": "string",   "description": "Originating ITSM platform"},
            "source_record_id":{"type": "string",   "description": "Original record ID"},
            "metadata":        {"type": "object",   "description": "Additional fields"},
        },
    },
    "unified_payment": {
        "name": "Unified Payment Record",
        "description": "Standardised payment record for CashApp agent anomaly detection on ACH/Wire/Check transactions.",
        "fields": {
            "payment_id":       {"type": "string",   "description": "Unique payment identifier (source-prefixed)"},
            "payment_type":     {"type": "string",   "description": "ACH, WIRE, or CHECK"},
            "amount":           {"type": "number",   "description": "Payment amount in currency"},
            "currency":         {"type": "string",   "description": "ISO 4217 currency code"},
            "sender":           {"type": "string",   "description": "Payer / sender name or ID"},
            "receiver":         {"type": "string",   "description": "Payee / receiver name"},
            "status":           {"type": "string",   "description": "PROPOSED, EXECUTED, CLEARED, REJECTED"},
            "initiated_at":     {"type": "datetime", "description": "ISO 8601 payment initiation timestamp"},
            "completed_at":     {"type": "datetime", "description": "ISO 8601 completion timestamp (nullable)"},
            "reference_number": {"type": "string",   "description": "Payment document / reference number"},
            "description":      {"type": "string",   "description": "Payment memo / description"},
            "source_system":    {"type": "string",   "description": "Originating system"},
            "metadata":         {"type": "object",   "description": "Additional fields"},
        },
    },
}


def get_target_schema_names() -> list[str]:
    return list(TARGET_SCHEMAS.keys())


def get_target_schema(name: str) -> dict:
    return TARGET_SCHEMAS[name]
