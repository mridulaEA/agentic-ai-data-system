"""Connector registry for managing available connectors."""
from __future__ import annotations

from typing import Optional

from src.connectors.base import BaseConnector
from src.connectors.simulated import (
    SAPConnector,
    SAPPaymentConnector,
    ServiceNowConnector,
    SnowflakeConnector,
    SalesforceConnector,
)


class ConnectorRegistry:
    def __init__(self) -> None:
        self._connectors: dict[str, BaseConnector] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        for cls in [SAPConnector, SAPPaymentConnector, ServiceNowConnector, SnowflakeConnector, SalesforceConnector]:
            c = cls()
            self._connectors[c.name] = c

    def register(self, connector: BaseConnector) -> None:
        self._connectors[connector.name] = connector

    def get(self, name: str) -> Optional[BaseConnector]:
        return self._connectors.get(name.lower())

    def list_all(self) -> list[dict]:
        return [c.describe() for c in self._connectors.values()]

    @property
    def names(self) -> list[str]:
        return list(self._connectors.keys())


_instance: Optional[ConnectorRegistry] = None


def get_connector_registry() -> ConnectorRegistry:
    global _instance
    if _instance is None:
        _instance = ConnectorRegistry()
    return _instance
