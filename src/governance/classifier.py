"""Governance classification engine: tier, risk, confidence routing, auto-approval."""
from __future__ import annotations

import logging

from src.models.governance import (
    ApprovalStatus,
    ConfidenceRoute,
    GovernanceTier,
    RiskLevel,
)
from src.persistence import repositories as repo

logger = logging.getLogger(__name__)

# Sources/targets that indicate write-back (Tier 3)
_WRITE_BACK_KEYWORDS = {"write_back", "writeback", "sync_back", "bidirectional"}

# Sources/targets that indicate sensitive data (Tier 2)
_SENSITIVE_KEYWORDS = {"payment", "payments", "financial", "pii", "hipaa", "salary", "ssn", "credit"}


def classify_governance_tier(source: str, target: str) -> GovernanceTier:
    """Classify mapping into governance tier based on source/target names."""
    combined = f"{source} {target}".lower()

    # Check for write-back schemas
    if any(kw in combined for kw in _WRITE_BACK_KEYWORDS):
        return GovernanceTier.TIER_3

    # Check for sensitive data
    if any(kw in combined for kw in _SENSITIVE_KEYWORDS):
        return GovernanceTier.TIER_2

    # Check pattern library for known tier
    pattern = repo.get_pattern(source.lower(), target.lower())
    if pattern:
        tier_val = pattern.get("governance_tier", "tier_1")
        try:
            return GovernanceTier(tier_val)
        except ValueError:
            pass

    return GovernanceTier.TIER_1


def classify_risk_level(tier: GovernanceTier, confidence: float) -> RiskLevel:
    """Derive risk level from governance tier and confidence score."""
    if tier == GovernanceTier.TIER_3:
        return RiskLevel.HIGH
    if tier == GovernanceTier.TIER_2:
        return RiskLevel.MEDIUM if confidence >= 0.80 else RiskLevel.HIGH
    # Tier 1
    if confidence >= 0.80:
        return RiskLevel.LOW
    return RiskLevel.MEDIUM


def determine_confidence_route(confidence: float) -> ConfidenceRoute:
    """Route based on confidence thresholds."""
    if confidence > 0.90:
        return ConfidenceRoute.EXPEDITED
    if confidence >= 0.80:
        return ConfidenceRoute.STANDARD
    return ConfidenceRoute.EXPERT


def should_auto_approve(tier: GovernanceTier, confidence: float) -> bool:
    """Tier 1 + confidence >= 0.90 qualifies for auto-approval."""
    return tier == GovernanceTier.TIER_1 and confidence >= 0.90


def classify_mapping(mapping_dict: dict) -> dict:
    """Main entry point: classify a mapping and return governance metadata."""
    source = mapping_dict.get("source_system", "")
    target = mapping_dict.get("target_schema", "")
    confidence = mapping_dict.get("confidence_score", 0.0)

    tier = classify_governance_tier(source, target)
    risk = classify_risk_level(tier, confidence)
    route = determine_confidence_route(confidence)
    auto = should_auto_approve(tier, confidence)

    if auto:
        approval_status = ApprovalStatus.AUTO_APPROVED
    elif route == ConfidenceRoute.EXPERT:
        approval_status = ApprovalStatus.NEEDS_EXPERT_REVIEW
    else:
        approval_status = ApprovalStatus.PENDING

    # Check pattern library for confidence threshold override
    pattern = repo.get_pattern(source.lower(), target.lower())
    pattern_id = pattern["id"] if pattern else None
    if pattern and not auto:
        threshold = pattern.get("confidence_threshold", 0.90)
        if tier == GovernanceTier.TIER_1 and confidence >= threshold:
            approval_status = ApprovalStatus.AUTO_APPROVED
            auto = True

    result = {
        "governance_tier": tier.value,
        "risk_level": risk.value,
        "confidence_route": route.value,
        "approval_status": approval_status.value,
        "pattern_id": pattern_id,
    }

    logger.info(
        "Governance classification: %s -> %s | tier=%s risk=%s route=%s status=%s",
        source, target, tier.value, risk.value, route.value, approval_status.value,
    )

    return result
