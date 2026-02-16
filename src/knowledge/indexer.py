"""Indexes normalized records into all knowledge base stores."""
from __future__ import annotations

import json
import logging
import uuid

logger = logging.getLogger(__name__)


class Indexer:
    """Bridges normalized records into vector, graph, and sparse stores."""

    def __init__(self, vector_store, graph_store, sparse_store) -> None:
        self.vector_store = vector_store
        self.graph_store = graph_store
        self.sparse_store = sparse_store

    def index_records(self, records: list[dict], target_schema: str, source_system: str) -> int:
        """Index a list of normalized records. Returns count indexed."""
        count = 0
        for rec in records:
            record_id = rec.get("payment_id") or rec.get("customer_id") or rec.get("incident_id") or str(uuid.uuid4())[:8]
            text = self._record_to_text(rec, target_schema)
            metadata = {
                "source_system": source_system,
                "target_schema": target_schema,
            }
            # Add key fields to metadata for filtering
            for key in ["payment_type", "status", "severity", "industry", "category"]:
                if key in rec and rec[key]:
                    metadata[key] = str(rec[key])
            if "amount" in rec and rec["amount"] is not None:
                metadata["amount"] = float(rec["amount"])

            self.vector_store.add_record(record_id, text, metadata)
            self.graph_store.add_record(record_id, rec, target_schema, source_system)
            self.sparse_store.add_record(record_id, text, metadata)
            count += 1

        logger.info("Indexed %d records into knowledge base (%s / %s)", count, source_system, target_schema)
        return count

    def _record_to_text(self, rec: dict, target_schema: str) -> str:
        """Convert a normalized record to a searchable text representation."""
        parts = []
        if target_schema == "unified_customer":
            parts.append(f"Customer: {rec.get('display_name', 'Unknown')}")
            if rec.get("email"):
                parts.append(f"Email: {rec['email']}")
            if rec.get("industry"):
                parts.append(f"Industry: {rec['industry']}")
            if rec.get("status"):
                parts.append(f"Status: {rec['status']}")
            addr = rec.get("address", {})
            if isinstance(addr, dict) and addr.get("city"):
                parts.append(f"Location: {addr.get('city', '')}, {addr.get('state', '')} {addr.get('country', '')}")

        elif target_schema == "unified_incident":
            parts.append(f"Incident: {rec.get('title', 'Unknown')}")
            if rec.get("severity"):
                parts.append(f"Severity: {rec['severity']}")
            if rec.get("status"):
                parts.append(f"Status: {rec['status']}")
            if rec.get("category"):
                parts.append(f"Category: {rec['category']}")
            if rec.get("assigned_team"):
                parts.append(f"Team: {rec['assigned_team']}")
            if rec.get("description"):
                parts.append(rec["description"][:200])

        elif target_schema == "unified_payment":
            parts.append(f"Payment {rec.get('payment_id', 'Unknown')}")
            parts.append(f"Type: {rec.get('payment_type', 'Unknown')}")
            parts.append(f"Amount: {rec.get('amount', 0)} {rec.get('currency', 'USD')}")
            parts.append(f"Receiver: {rec.get('receiver', 'Unknown')}")
            if rec.get("description"):
                parts.append(f"Memo: {rec['description']}")
            if rec.get("status"):
                parts.append(f"Status: {rec['status']}")

        else:
            parts.append(json.dumps(rec, default=str)[:500])

        return " | ".join(parts)
