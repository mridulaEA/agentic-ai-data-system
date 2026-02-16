"""Agent registry for managing available agents."""
from __future__ import annotations

from typing import Optional

from src.agents.base import BaseAgent


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.name] = agent

    def get(self, name: str) -> Optional[BaseAgent]:
        return self._agents.get(name.lower())

    def list_all(self) -> list[dict]:
        return [
            {"name": a.name, "description": a.description}
            for a in self._agents.values()
        ]

    @property
    def names(self) -> list[str]:
        return list(self._agents.keys())
