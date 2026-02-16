"""NetworkX-backed knowledge graph for relationship-aware retrieval."""
from __future__ import annotations

import json
import logging
from collections import defaultdict
from pathlib import Path

import networkx as nx

from src.config import get_settings

logger = logging.getLogger(__name__)


class GraphStore:
    """Knowledge graph capturing relationships between entities in normalized records."""

    def __init__(self) -> None:
        self.graph = nx.DiGraph()
        self._event_count = 0

    def initialize(self) -> None:
        settings = get_settings()
        path = Path(settings.graph_persist_path)
        if path.exists():
            try:
                data = json.loads(path.read_text())
                self.graph = nx.node_link_graph(data)
                logger.info("GraphStore loaded: %d nodes, %d edges", self.graph.number_of_nodes(), self.graph.number_of_edges())
            except Exception as e:
                logger.warning("GraphStore load failed: %s", e)
                self.graph = nx.DiGraph()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)

    def persist(self) -> None:
        settings = get_settings()
        path = Path(settings.graph_persist_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = nx.node_link_data(self.graph)
        path.write_text(json.dumps(data, default=str))

    def _ensure_node(self, node_id: str, node_type: str, **props) -> None:
        if self.graph.has_node(node_id):
            self.graph.nodes[node_id].update(props)
            self.graph.nodes[node_id]["weight"] = self.graph.nodes[node_id].get("weight", 0) + 1
        else:
            self.graph.add_node(node_id, node_type=node_type, weight=1, **props)

    def _ensure_edge(self, source: str, target: str, relation: str) -> None:
        if self.graph.has_edge(source, target):
            self.graph[source][target]["weight"] = self.graph[source][target].get("weight", 0) + 1
        else:
            self.graph.add_edge(source, target, relation=relation, weight=1)

    def add_record(self, record_id: str, data: dict, target_schema: str, source_system: str) -> None:
        """Extract entities from a normalized record and add to graph."""
        self._event_count += 1

        # Record node
        self._ensure_node(f"record:{record_id}", "record", label=record_id, schema=target_schema)

        # Source system node
        self._ensure_node(f"system:{source_system}", "system", label=source_system)
        self._ensure_edge(f"record:{record_id}", f"system:{source_system}", "from_system")

        # Schema node
        self._ensure_node(f"schema:{target_schema}", "schema", label=target_schema)
        self._ensure_edge(f"record:{record_id}", f"schema:{target_schema}", "conforms_to")

        # Extract entities based on schema type
        if target_schema == "unified_customer":
            name = data.get("display_name", "")
            if name:
                self._ensure_node(f"customer:{name}", "customer", label=name)
                self._ensure_edge(f"record:{record_id}", f"customer:{name}", "describes")
            industry = data.get("industry", "")
            if industry:
                self._ensure_node(f"industry:{industry}", "industry", label=industry)
                self._ensure_edge(f"customer:{name}", f"industry:{industry}", "in_industry")

        elif target_schema == "unified_incident":
            title = data.get("title", "")
            team = data.get("assigned_team", "")
            if title:
                self._ensure_node(f"incident:{record_id}", "incident", label=title[:80])
            if team:
                self._ensure_node(f"team:{team}", "team", label=team)
                self._ensure_edge(f"incident:{record_id}", f"team:{team}", "assigned_to")

        elif target_schema == "unified_payment":
            receiver = data.get("receiver", "")
            ptype = data.get("payment_type", "")
            if receiver:
                self._ensure_node(f"payee:{receiver}", "payee", label=receiver)
                self._ensure_edge(f"record:{record_id}", f"payee:{receiver}", "pays")
            if ptype:
                self._ensure_node(f"ptype:{ptype}", "payment_type", label=ptype)
                self._ensure_edge(f"record:{record_id}", f"ptype:{ptype}", "via_method")

        if self._event_count % 20 == 0:
            self.persist()

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        if self.graph.number_of_nodes() == 0:
            return []

        query_terms = query.lower().split()
        scored_nodes: dict[str, float] = {}

        for node_id, data in self.graph.nodes(data=True):
            label = str(data.get("label", "")).lower()
            node_type = str(data.get("node_type", "")).lower()
            score = 0.0
            for term in query_terms:
                if term in label:
                    score += 0.6
                if term in node_type:
                    score += 0.2
                if term in node_id.lower():
                    score += 0.3
            weight = data.get("weight", 1)
            score *= (1 + 0.1 * min(weight, 10))
            if score > 0:
                scored_nodes[node_id] = score

        top_nodes = sorted(scored_nodes.items(), key=lambda x: x[1], reverse=True)[:top_k]

        results = []
        for node_id, score in top_nodes:
            node_data = dict(self.graph.nodes[node_id])
            neighbors = []
            for neighbor in list(self.graph.neighbors(node_id))[:5]:
                edge_data = self.graph[node_id][neighbor]
                neighbor_data = self.graph.nodes[neighbor]
                neighbors.append({
                    "id": neighbor, "label": neighbor_data.get("label", ""),
                    "relation": edge_data.get("relation", ""),
                })
            for pred in list(self.graph.predecessors(node_id))[:3]:
                edge_data = self.graph[pred][node_id]
                pred_data = self.graph.nodes[pred]
                neighbors.append({
                    "id": pred, "label": pred_data.get("label", ""),
                    "relation": f"(incoming) {edge_data.get('relation', '')}",
                })

            context_text = f"{node_data.get('label', node_id)} [{node_data.get('node_type', '')}]"
            if neighbors:
                rel_strs = [f"{n['relation']} -> {n['label']}" for n in neighbors[:5]]
                context_text += " | " + "; ".join(rel_strs)

            results.append({
                "id": node_id, "text": context_text,
                "metadata": node_data, "score": min(1.0, score), "source": "graph",
            })
        return results

    @property
    def stats(self) -> dict:
        type_counts = defaultdict(int)
        for _, data in self.graph.nodes(data=True):
            type_counts[data.get("node_type", "unknown")] += 1
        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "node_types": dict(type_counts),
        }
