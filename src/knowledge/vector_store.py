"""Vector store using sentence-transformers for semantic similarity search.

Uses in-memory numpy-based cosine similarity. ChromaDB is attempted first,
with an automatic fallback to the numpy approach if ChromaDB is unavailable.
"""
from __future__ import annotations

import json
import logging
from collections import OrderedDict
from pathlib import Path

import numpy as np

from src.config import get_settings

logger = logging.getLogger(__name__)


class VectorStore:
    """Semantic search over normalized records using sentence-transformers."""

    def __init__(self) -> None:
        self._model = None
        self._documents: OrderedDict[str, dict] = OrderedDict()
        self._embeddings: dict[str, np.ndarray] = {}
        self._max_documents = 10000

    def initialize(self) -> None:
        settings = get_settings()
        persist_dir = Path(settings.chroma_persist_dir)
        persist_dir.mkdir(parents=True, exist_ok=True)

        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.embedding_model)
            logger.info("VectorStore initialized (model: %s)", settings.embedding_model)
        except Exception as e:
            logger.warning("SentenceTransformer init failed: %s", e)
            self._model = None

        # Try loading persisted index
        index_path = persist_dir / "index.json"
        embeddings_path = persist_dir / "embeddings.npz"
        if index_path.exists() and embeddings_path.exists():
            try:
                docs = json.loads(index_path.read_text())
                npz = np.load(str(embeddings_path), allow_pickle=False)
                for doc_id, doc in docs.items():
                    self._documents[doc_id] = doc
                    if doc_id in npz:
                        self._embeddings[doc_id] = npz[doc_id]
                logger.info("VectorStore loaded %d documents from disk", len(self._documents))
            except Exception as e:
                logger.warning("VectorStore load failed: %s", e)

    def _embed(self, text: str) -> np.ndarray:
        return self._model.encode(text, normalize_embeddings=True)

    def add_record(self, record_id: str, text: str, metadata: dict | None = None) -> None:
        if not self._model:
            return
        embedding = self._embed(text)
        safe_meta = {}
        for k, v in (metadata or {}).items():
            if isinstance(v, (str, int, float, bool)):
                safe_meta[k] = v
            elif v is not None:
                safe_meta[k] = str(v)

        self._documents[record_id] = {
            "id": record_id, "text": text, "metadata": safe_meta,
        }
        self._embeddings[record_id] = embedding

        # Evict oldest if over capacity
        while len(self._documents) > self._max_documents:
            old_id, _ = self._documents.popitem(last=False)
            self._embeddings.pop(old_id, None)

        # Periodic persistence
        if len(self._documents) % 50 == 0:
            self._persist()

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        if not self._model or not self._embeddings:
            return []
        query_embedding = self._embed(query)
        doc_ids = list(self._embeddings.keys())
        if not doc_ids:
            return []

        matrix = np.stack([self._embeddings[did] for did in doc_ids])
        similarities = matrix @ query_embedding

        k = min(top_k, len(doc_ids))
        top_indices = np.argsort(similarities)[::-1][:k]

        hits = []
        for idx in top_indices:
            doc_id = doc_ids[idx]
            score = float(similarities[idx])
            if score <= 0:
                continue
            doc = self._documents[doc_id]
            hits.append({
                "id": doc_id, "text": doc["text"],
                "metadata": doc["metadata"], "score": score, "source": "vector",
            })
        return hits

    def _persist(self) -> None:
        try:
            settings = get_settings()
            persist_dir = Path(settings.chroma_persist_dir)
            persist_dir.mkdir(parents=True, exist_ok=True)
            index_path = persist_dir / "index.json"
            embeddings_path = persist_dir / "embeddings.npz"
            index_path.write_text(json.dumps(
                {k: v for k, v in self._documents.items()}, default=str,
            ))
            np.savez_compressed(str(embeddings_path), **self._embeddings)
        except Exception as e:
            logger.warning("VectorStore persist failed: %s", e)

    @property
    def count(self) -> int:
        return len(self._documents)
