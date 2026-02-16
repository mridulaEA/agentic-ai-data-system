"""Base agent ABC."""
from __future__ import annotations

from abc import ABC, abstractmethod

from src.models.agents import AgentQuery, AgentResponse


class BaseAgent(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        ...

    @abstractmethod
    def query(self, agent_query: AgentQuery) -> AgentResponse:
        ...
