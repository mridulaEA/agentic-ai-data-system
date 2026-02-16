"""LLM provider abstraction with OpenAI, Anthropic, and offline fallback."""
from __future__ import annotations

import json
import logging
from typing import Optional

from src.config import get_settings

logger = logging.getLogger(__name__)


class LLMProvider:
    """Unified LLM interface supporting OpenAI, Anthropic, and heuristic fallback."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client = None
        self._provider: Optional[str] = None
        self._initialize()

    def _initialize(self) -> None:
        settings = self._settings
        if settings.llm_provider == "openai" and settings.openai_api_key:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=settings.openai_api_key)
                self._provider = "openai"
                logger.info("LLM initialized: OpenAI %s", settings.openai_model)
            except ImportError:
                logger.warning("openai package not installed")
        elif settings.llm_provider == "anthropic" and settings.anthropic_api_key:
            try:
                from anthropic import Anthropic
                self._client = Anthropic(api_key=settings.anthropic_api_key)
                self._provider = "anthropic"
                logger.info("LLM initialized: Anthropic %s", settings.anthropic_model)
            except ImportError:
                logger.warning("anthropic package not installed")

        if not self._client:
            logger.info("LLM: no API key configured, using heuristic fallback")

    @property
    def available(self) -> bool:
        return self._client is not None

    @property
    def provider_name(self) -> str:
        return self._provider or "fallback"

    def generate_json(self, system_prompt: str, user_prompt: str) -> Optional[dict]:
        """Call LLM and parse JSON response. Returns None on failure."""
        if not self._client:
            return None

        try:
            if self._provider == "openai":
                resp = self._client.chat.completions.create(
                    model=self._settings.openai_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"},
                )
                return json.loads(resp.choices[0].message.content)

            elif self._provider == "anthropic":
                resp = self._client.messages.create(
                    model=self._settings.anthropic_model,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                    max_tokens=2048,
                    temperature=0.1,
                )
                content = resp.content[0].text
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)

        except Exception as e:
            logger.error("LLM call failed: %s", e)
            return None

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        """Call LLM and return text response."""
        if not self._client:
            return ""

        try:
            if self._provider == "openai":
                resp = self._client.chat.completions.create(
                    model=self._settings.openai_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.3,
                    max_tokens=1024,
                )
                return resp.choices[0].message.content

            elif self._provider == "anthropic":
                resp = self._client.messages.create(
                    model=self._settings.anthropic_model,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                    max_tokens=1024,
                    temperature=0.3,
                )
                return resp.content[0].text

        except Exception as e:
            logger.error("LLM text call failed: %s", e)
            return ""


_instance: Optional[LLMProvider] = None


def get_llm() -> LLMProvider:
    global _instance
    if _instance is None:
        _instance = LLMProvider()
    return _instance
