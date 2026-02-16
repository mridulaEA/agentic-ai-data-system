"""JSON upload connector for arbitrary schema + data."""
from __future__ import annotations

from typing import Any

from src.connectors.base import BaseConnector


class JSONUploadConnector(BaseConnector):
    """Accepts arbitrary JSON schema and data uploaded by the user."""

    def __init__(self, schema: dict[str, Any], data: list[dict[str, Any]], connector_name: str = "json_upload"):
        self._schema = schema
        self._data = data
        self._name = connector_name

    @property
    def name(self) -> str:
        return self._name

    @property
    def system_type(self) -> str:
        return "JSON Upload"

    def discover_schema(self) -> dict[str, Any]:
        return self._schema

    def fetch_data(self) -> list[dict[str, Any]]:
        return self._data
