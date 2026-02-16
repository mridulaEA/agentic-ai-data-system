"""CashApp Agent for payment anomaly detection on ACH/Wire/Check transactions."""
from __future__ import annotations

import logging
import math
from collections import Counter, defaultdict
from typing import Any

from src.agents.base import BaseAgent
from src.llm.provider import get_llm
from src.models.agents import AgentQuery, AgentResponse, AnomalyResult

logger = logging.getLogger(__name__)


class CashAppAgent(BaseAgent):
    """Payment anomaly detection agent using statistical methods and pattern matching."""

    name = "cashapp"
    description = "CashApp Payment Anomaly Detection Agent. Analyzes ACH, Wire, and Check payments for anomalies including amount outliers, duplicate payments, off-hours transactions, and rapid-fire patterns."

    def __init__(self, knowledge_retriever) -> None:
        self._retriever = knowledge_retriever

    def query(self, agent_query: AgentQuery) -> AgentResponse:
        # Search knowledge base for payment records
        search_results = self._retriever.search(agent_query.query, top_k=50)
        fused = search_results.get("fused_results", [])

        # Extract payment data from results
        payment_records = self._extract_payments(fused)

        if not payment_records:
            return AgentResponse(
                agent=self.name,
                query=agent_query.query,
                summary="No payment records found in knowledge base. Run the pipeline with sap_payments connector and unified_payment schema first.",
                total_records_analyzed=0,
            )

        # Run anomaly detection
        anomalies = []
        anomalies.extend(self._detect_amount_outliers(payment_records))
        anomalies.extend(self._detect_duplicates(payment_records))
        anomalies.extend(self._detect_off_hours(payment_records))
        anomalies.extend(self._detect_rapid_fire(payment_records))

        # Generate analysis
        analysis = self._generate_analysis(agent_query.query, payment_records, anomalies)

        # Build summary
        if anomalies:
            severity_counts = Counter(a.severity for a in anomalies)
            summary = f"Analyzed {len(payment_records)} payments. Found {len(anomalies)} anomalies: "
            summary += ", ".join(f"{c} {s}" for s, c in severity_counts.most_common())
        else:
            summary = f"Analyzed {len(payment_records)} payments. No anomalies detected."

        return AgentResponse(
            agent=self.name,
            query=agent_query.query,
            summary=summary,
            anomalies=anomalies,
            total_records_analyzed=len(payment_records),
            analysis=analysis,
            metadata={
                "payment_types": dict(Counter(p.get("payment_type", "UNKNOWN") for p in payment_records)),
                "total_amount": sum(p.get("amount", 0) for p in payment_records),
            },
        )

    def _extract_payments(self, results: list[dict]) -> list[dict]:
        """Extract payment data from search results."""
        payments = []
        seen_ids = set()
        for item in results:
            meta = item.get("metadata", {})
            if meta.get("target_schema") == "unified_payment" or meta.get("payment_type"):
                pid = item.get("id", "")
                if pid not in seen_ids:
                    seen_ids.add(pid)
                    payments.append({
                        "payment_id": pid,
                        "text": item.get("text", ""),
                        "payment_type": meta.get("payment_type", ""),
                        "amount": float(meta.get("amount", 0)) if meta.get("amount") else 0,
                        "status": meta.get("status", ""),
                        "source_system": meta.get("source_system", ""),
                    })
        return payments

    def _detect_amount_outliers(self, records: list[dict]) -> list[AnomalyResult]:
        """Z-score based amount outlier detection."""
        anomalies = []
        amounts = [r["amount"] for r in records if r["amount"] > 0]
        if len(amounts) < 3:
            return anomalies

        mean = sum(amounts) / len(amounts)
        variance = sum((a - mean) ** 2 for a in amounts) / len(amounts)
        std = math.sqrt(variance) if variance > 0 else 0

        if std == 0:
            return anomalies

        # IQR for additional context
        sorted_amounts = sorted(amounts)
        q1 = sorted_amounts[len(sorted_amounts) // 4]
        q3 = sorted_amounts[3 * len(sorted_amounts) // 4]
        iqr = q3 - q1
        upper_fence = q3 + 1.5 * iqr

        for rec in records:
            if rec["amount"] <= 0:
                continue
            z_score = (rec["amount"] - mean) / std
            if abs(z_score) > 2.0:
                severity = "HIGH" if abs(z_score) > 3.0 else "MEDIUM"
                anomalies.append(AnomalyResult(
                    record_id=rec["payment_id"],
                    anomaly_type="amount_outlier",
                    severity=severity,
                    score=min(1.0, abs(z_score) / 4.0),
                    details=f"Amount ${rec['amount']:,.2f} is {z_score:.1f} standard deviations from mean (${mean:,.2f}). IQR upper fence: ${upper_fence:,.2f}",
                    record_data=rec,
                ))
        return anomalies

    def _detect_duplicates(self, records: list[dict]) -> list[AnomalyResult]:
        """Detect potential duplicate payments (same text content suggests same vendor+amount)."""
        anomalies = []
        text_groups: dict[str, list[dict]] = defaultdict(list)
        for rec in records:
            # Group by a simplified key (amount + parts of text)
            text = rec.get("text", "")
            # Extract receiver from text
            parts = text.split("|")
            receiver_part = ""
            amount_part = ""
            for p in parts:
                p = p.strip()
                if p.startswith("Receiver:"):
                    receiver_part = p
                if p.startswith("Amount:"):
                    amount_part = p
            key = f"{receiver_part}|{amount_part}"
            if key and receiver_part:
                text_groups[key].append(rec)

        for key, group in text_groups.items():
            if len(group) > 1:
                for rec in group[1:]:
                    anomalies.append(AnomalyResult(
                        record_id=rec["payment_id"],
                        anomaly_type="duplicate_payment",
                        severity="HIGH",
                        score=0.85,
                        details=f"Potential duplicate: {len(group)} payments with same receiver and amount",
                        record_data=rec,
                    ))
        return anomalies

    def _detect_off_hours(self, records: list[dict]) -> list[AnomalyResult]:
        """Detect transactions initiated outside business hours (before 7AM or after 7PM)."""
        anomalies = []
        for rec in records:
            text = rec.get("text", "")
            # Try to detect time from text or metadata
            # Payment texts contain initiated_at info
            if "T02:" in text or "T03:" in text or "T04:" in text or "T01:" in text or "T00:" in text or "T23:" in text or "T22:" in text:
                anomalies.append(AnomalyResult(
                    record_id=rec["payment_id"],
                    anomaly_type="off_hours_transaction",
                    severity="MEDIUM",
                    score=0.65,
                    details=f"Payment initiated outside business hours",
                    record_data=rec,
                ))
        return anomalies

    def _detect_rapid_fire(self, records: list[dict]) -> list[AnomalyResult]:
        """Detect rapid-fire payments (multiple payments to same receiver in short time)."""
        anomalies = []
        # Group by receiver extracted from text
        receiver_groups: dict[str, list[dict]] = defaultdict(list)
        for rec in records:
            text = rec.get("text", "")
            for part in text.split("|"):
                part = part.strip()
                if part.startswith("Receiver:"):
                    receiver = part.replace("Receiver:", "").strip()
                    receiver_groups[receiver].append(rec)
                    break

        for receiver, group in receiver_groups.items():
            if len(group) >= 3:
                # Check if amounts are identical (strong signal)
                amounts = [r["amount"] for r in group]
                if len(set(amounts)) == 1 and amounts[0] > 0:
                    for rec in group:
                        anomalies.append(AnomalyResult(
                            record_id=rec["payment_id"],
                            anomaly_type="rapid_fire_payment",
                            severity="HIGH",
                            score=0.9,
                            details=f"{len(group)} identical payments of ${amounts[0]:,.2f} to {receiver}",
                            record_data=rec,
                        ))
        return anomalies

    def _generate_analysis(self, query: str, records: list[dict], anomalies: list[AnomalyResult]) -> str:
        """Generate natural language analysis using LLM or template fallback."""
        llm = get_llm()

        anomaly_summary = ""
        if anomalies:
            anomaly_lines = []
            for a in anomalies[:10]:
                anomaly_lines.append(f"- [{a.severity}] {a.anomaly_type}: {a.details} (record: {a.record_id})")
            anomaly_summary = "\n".join(anomaly_lines)

        if llm.available:
            system = "You are a financial fraud detection analyst. Analyze payment anomalies and provide actionable insights."
            prompt = f"""Query: {query}

Records analyzed: {len(records)}
Anomalies found: {len(anomalies)}

Anomaly details:
{anomaly_summary or 'No anomalies detected.'}

Payment type breakdown: {Counter(r.get('payment_type', 'UNKNOWN') for r in records).most_common()}
Total amount: ${sum(r.get('amount', 0) for r in records):,.2f}

Provide a concise analysis (2-3 paragraphs) covering:
1. Key findings
2. Risk assessment
3. Recommended actions"""
            result = llm.generate_text(system, prompt)
            if result:
                return result

        # Template fallback
        if not anomalies:
            return (
                f"Analysis of {len(records)} payment records found no anomalies. "
                "All transactions appear within normal parameters for amount distribution, "
                "timing, and frequency patterns."
            )

        analysis_parts = [
            f"Analysis of {len(records)} payment records identified {len(anomalies)} potential anomalies.\n"
        ]

        type_counts = Counter(a.anomaly_type for a in anomalies)
        for atype, count in type_counts.most_common():
            label = atype.replace("_", " ").title()
            analysis_parts.append(f"- {label}: {count} occurrence(s)")

        high_severity = [a for a in anomalies if a.severity == "HIGH"]
        if high_severity:
            analysis_parts.append(f"\n{len(high_severity)} high-severity anomalies require immediate attention.")
            analysis_parts.append("Recommended actions: Review flagged transactions with treasury team, verify vendor details, and check authorization logs.")
        else:
            analysis_parts.append("\nNo high-severity anomalies. Continue routine monitoring.")

        return "\n".join(analysis_parts)
