"""Hybrid retriever combining vector, graph, and sparse search with RRF fusion."""
from __future__ import annotations

import logging
import time

from src.knowledge.vector_store import VectorStore
from src.knowledge.graph_store import GraphStore
from src.knowledge.sparse_store import SparseStore

logger = logging.getLogger(__name__)


class HybridRetriever:
    """Combines vector, graph, and sparse retrieval using Reciprocal Rank Fusion."""

    def __init__(
        self,
        vector_store: VectorStore,
        graph_store: GraphStore,
        sparse_store: SparseStore,
        vector_weight: float = 0.4,
        graph_weight: float = 0.35,
        sparse_weight: float = 0.25,
        rrf_k: int = 60,
    ) -> None:
        self.vector_store = vector_store
        self.graph_store = graph_store
        self.sparse_store = sparse_store
        self.vector_weight = vector_weight
        self.graph_weight = graph_weight
        self.sparse_weight = sparse_weight
        self.rrf_k = rrf_k

    def search(self, query: str, top_k: int = 10) -> dict:
        start = time.time()

        vector_results = self.vector_store.search(query, top_k=top_k)
        graph_results = self.graph_store.search(query, top_k=top_k)
        sparse_results = self.sparse_store.search(query, top_k=top_k)

        fused = self._rrf_fuse(vector_results, graph_results, sparse_results, top_k)
        elapsed = (time.time() - start) * 1000

        logger.info(
            "Hybrid search: v=%d g=%d s=%d fused=%d (%.1fms)",
            len(vector_results), len(graph_results), len(sparse_results), len(fused), elapsed,
        )

        return {
            "query": query,
            "vector_results": vector_results,
            "graph_results": graph_results,
            "sparse_results": sparse_results,
            "fused_results": fused,
            "retrieval_time_ms": round(elapsed, 1),
        }

    def _rrf_fuse(self, vector_results, graph_results, sparse_results, top_k) -> list[dict]:
        scores: dict[str, float] = {}
        texts: dict[str, str] = {}
        metadata_map: dict[str, dict] = {}
        sources_map: dict[str, list[str]] = {}

        def _process(results, weight, source_name):
            for rank, item in enumerate(results):
                item_id = item.get("id", item.get("text", "")[:50])
                rrf_score = weight / (self.rrf_k + rank + 1)
                scores[item_id] = scores.get(item_id, 0) + rrf_score
                texts[item_id] = item.get("text", "")
                metadata_map[item_id] = item.get("metadata", {})
                if item_id not in sources_map:
                    sources_map[item_id] = []
                sources_map[item_id].append(source_name)

        _process(vector_results, self.vector_weight, "vector")
        _process(graph_results, self.graph_weight, "graph")
        _process(sparse_results, self.sparse_weight, "sparse")

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        max_score = ranked[0][1] if ranked else 1.0

        return [
            {
                "id": item_id,
                "text": texts.get(item_id, ""),
                "metadata": metadata_map.get(item_id, {}),
                "score": score / max(max_score, 1e-6),
                "sources": sources_map.get(item_id, []),
            }
            for item_id, score in ranked
        ]

    @property
    def stats(self) -> dict:
        return {
            "vector_count": self.vector_store.count,
            "graph": self.graph_store.stats,
            "sparse_count": self.sparse_store.count,
            "weights": {
                "vector": self.vector_weight,
                "graph": self.graph_weight,
                "sparse": self.sparse_weight,
            },
        }
