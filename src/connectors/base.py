"""Base connector ABC."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseConnector(ABC):
    """Abstract base class for enterprise system connectors."""

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def system_type(self) -> str:
        ...

    @abstractmethod
    def discover_schema(self) -> dict[str, Any]:
        """Discover and return the schema of the connected system."""
        ...

    @abstractmethod
    def fetch_data(self) -> list[dict[str, Any]]:
        """Fetch sample data from the connected system."""
        ...

    def describe(self) -> dict[str, Any]:
        schema = self.discover_schema()
        return {
            "name": self.name,
            "system_type": self.system_type,
            "table": schema.get("table", ""),
            "description": schema.get("description", ""),
            "field_count": len(schema.get("fields", {})),
        }
