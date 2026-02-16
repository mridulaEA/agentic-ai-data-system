"""Agent-related models."""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class AgentQuery(BaseModel):
    query: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class AnomalyResult(BaseModel):
    record_id: str = ""
    anomaly_type: str = ""
    severity: str = "MEDIUM"
    score: float = 0.0
    details: str = ""
    record_data: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    agent: str
    query: str
    summary: str = ""
    anomalies: list[AnomalyResult] = Field(default_factory=list)
    total_records_analyzed: int = 0
    analysis: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
