"""Data quality models."""
from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):
    field: str
    issue_type: str
    severity: str = "WARNING"
    message: str = ""
    record_index: int = 0


class QualityReport(BaseModel):
    total_records: int = 0
    valid_records: int = 0
    quality_score: float = 0.0
    issues: list[ValidationIssue] = Field(default_factory=list)
    field_completeness: dict[str, float] = Field(default_factory=dict)
    summary: str = ""
