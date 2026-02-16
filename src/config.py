"""Application configuration using Pydantic Settings."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


class Settings(BaseSettings):
    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    embedding_model: str = "all-MiniLM-L6-v2"

    chroma_persist_dir: str = str(DATA_DIR / "chroma")
    graph_persist_path: str = str(DATA_DIR / "graph" / "knowledge_graph.json")
    sqlite_path: str = str(DATA_DIR / "sqlite" / "metadata.db")

    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = '["*"]'

    @property
    def cors_origin_list(self) -> list[str]:
        return json.loads(self.cors_origins)

    @property
    def has_llm_key(self) -> bool:
        if self.llm_provider == "openai":
            return bool(self.openai_api_key)
        return bool(self.anthropic_api_key)

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
