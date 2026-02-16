"""Governance enums and models for tier classification, audit trail, and schema versioning."""
from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class GovernanceTier(str, Enum):
    TIER_1 = "tier_1"  # Read-only, non-sensitive
    TIER_2 = "tier_2"  # Read-only, sensitive
    TIER_3 = "tier_3"  # Write-back


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    AUTO_APPROVED = "auto_approved"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_EXPERT_REVIEW = "needs_expert_review"


class ConfidenceRoute(str, Enum):
    EXPEDITED = "expedited"    # confidence > 0.90
    STANDARD = "standard"      # 0.80 <= confidence <= 0.90
    EXPERT = "expert"          # confidence < 0.80


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AuditAction(str, Enum):
    MAPPING_GENERATED = "mapping_generated"
    MAPPING_AUTO_APPROVED = "mapping_auto_approved"
    MAPPING_APPROVED = "mapping_approved"
    MAPPING_REJECTED = "mapping_rejected"
    SCHEMA_DISCOVERED = "schema_discovered"
    SCHEMA_CHANGE_DETECTED = "schema_change_detected"
    PATTERN_CREATED = "pattern_created"
    PIPELINE_STARTED = "pipeline_started"
    PIPELINE_COMPLETED = "pipeline_completed"
    PIPELINE_GOVERNANCE_HOLD = "pipeline_governance_hold"


class AuditEntry(BaseModel):
    id: str = ""
    action: str
    entity_type: str  # "mapping", "schema", "pattern", "pipeline"
    entity_id: str
    actor: str = "system"
    details: dict[str, Any] = Field(default_factory=dict)
    timestamp: str = ""


class GovernanceDecision(BaseModel):
    governance_tier: str = GovernanceTier.TIER_1.value
    risk_level: str = RiskLevel.LOW.value
    approval_status: str = ApprovalStatus.PENDING.value
    confidence_route: str = ConfidenceRoute.STANDARD.value
    approved_by: Optional[str] = None
    rejection_reason: Optional[str] = None


class SchemaVersion(BaseModel):
    id: str = ""
    system_name: str
    table_name: str = ""
    version_number: int = 1
    schema_hash: str = ""
    fields_json: str = ""
    changes_json: str = ""
    created_at: str = ""


class PatternLibraryEntry(BaseModel):
    id: str = ""
    source_system: str
    target_schema: str
    governance_tier: str = GovernanceTier.TIER_1.value
    risk_level: str = RiskLevel.LOW.value
    confidence_threshold: float = 0.90
    description: str = ""
    created_at: str = ""
