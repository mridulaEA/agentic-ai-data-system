"""Data record models for raw and normalized records."""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class RawRecord(BaseModel):
    source_system: str
    source_table: str = ""
    data: dict[str, Any] = Field(default_factory=dict)


class NormalizedRecord(BaseModel):
    id: str = ""
    source_system: str = ""
    target_schema: str = ""
    data: dict[str, Any] = Field(default_factory=dict)
    quality_score: Optional[float] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
