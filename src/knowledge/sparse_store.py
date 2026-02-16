"""BM25-based sparse retrieval for keyword search."""
from __future__ import annotations

import re
import logging
from collections import OrderedDict

from rank_bm25 import BM25Okapi

logger = logging.getLogger(__name__)


class SparseStore:
    """BM25 keyword search over indexed records."""

    def __init__(self, max_documents: int = 10000) -> None:
        self.max_documents = max_documents
        self._documents: OrderedDict[str, dict] = OrderedDict()
        self._bm25: BM25Okapi | None = None
        self._dirty = True

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _rebuild_index(self) -> None:
        if not self._documents:
            self._bm25 = None
            return
        corpus = [self._tokenize(doc["text"]) for doc in self._documents.values()]
        self._bm25 = BM25Okapi(corpus)
        self._dirty = False

    def add_record(self, record_id: str, text: str, metadata: dict | None = None) -> None:
        self._documents[record_id] = {
            "id": record_id, "text": text, "metadata": metadata or {},
        }
        self._dirty = True
        while len(self._documents) > self.max_documents:
            self._documents.popitem(last=False)

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        if not self._documents:
            return []
        if self._dirty:
            self._rebuild_index()
        if not self._bm25:
            return []

        tokens = self._tokenize(query)
        if not tokens:
            return []

        scores = self._bm25.get_scores(tokens)
        doc_ids = list(self._documents.keys())
        scored = sorted(zip(doc_ids, scores), key=lambda x: x[1], reverse=True)[:top_k]

        if not scored:
            return []
        max_score = max(s for _, s in scored)

        results = []
        for doc_id, score in scored:
            if max_score > 0 and score <= 0:
                continue
            doc = self._documents[doc_id]
            norm_score = score / max(max_score, 1e-6) if max_score > 0 else 0.0
            results.append({
                "id": doc_id, "text": doc["text"],
                "metadata": doc["metadata"], "score": norm_score, "source": "sparse",
            })
        return results

    @property
    def count(self) -> int:
        return len(self._documents)
