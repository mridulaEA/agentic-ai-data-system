"""API routes for AI agents."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from src.models.agents import AgentQuery

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
def list_agents(request: Request):
    registry = request.app.state.agent_registry
    return {"agents": registry.list_all()}


@router.post("/{name}/query")
def query_agent(name: str, payload: dict, request: Request):
    registry = request.app.state.agent_registry
    agent = registry.get(name)
    if not agent:
        raise HTTPException(404, f"Agent '{name}' not found")

    query = AgentQuery(
        query=payload.get("query", ""),
        parameters=payload.get("parameters", {}),
    )
    if not query.query:
        raise HTTPException(400, "'query' field is required")

    response = agent.query(query)
    return response.model_dump()
