"""Schema models for source/target schema definitions and field mappings."""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class FieldInfo(BaseModel):
    type: str
    description: str


class SourceSchema(BaseModel):
    system: str
    table: str
    description: str
    fields: dict[str, FieldInfo]

    @property
    def field_count(self) -> int:
        return len(self.fields)


class TargetSchema(BaseModel):
    name: str
    description: str
    fields: dict[str, Any]


class FieldMapping(BaseModel):
    target_field: str
    source_field: Optional[str] = None
    transformation: str = "direct"
    example_input: Any = None
    example_output: Any = None


class SchemaMapping(BaseModel):
    id: str = ""
    source_system: str
    source_table: str = ""
    target_schema: str
    confidence_score: float = 0.0
    field_mappings: list[FieldMapping] = Field(default_factory=list)
    unmapped_source_fields: list[dict] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    transformation_notes: str = ""
    approved: bool = False
    # Governance fields (backward-compatible defaults)
    governance_tier: str = "tier_1"
    risk_level: str = "low"
    approval_status: str = "pending"
    confidence_route: str = "standard"
    approved_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    version: int = 1
    pattern_id: Optional[str] = None
