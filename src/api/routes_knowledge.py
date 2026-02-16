"""API routes for knowledge base indexing and search."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/index")
def index_records(payload: dict, request: Request):
    records = payload.get("records", [])
    target_schema = payload.get("target_schema", "")
    source_system = payload.get("source_system", "")

    if not records:
        raise HTTPException(400, "'records' list is required")

    indexer = request.app.state.indexer
    count = indexer.index_records(records, target_schema, source_system)
    return {"indexed": count, "target_schema": target_schema}


@router.get("/search")
def search_knowledge(q: str, top_k: int = 10, request: Request = None):
    if not q:
        raise HTTPException(400, "'q' query parameter is required")

    retriever = request.app.state.retriever
    results = retriever.search(q, top_k=top_k)
    return results


@router.get("/stats")
def knowledge_stats(request: Request):
    retriever = request.app.state.retriever
    return retriever.stats
