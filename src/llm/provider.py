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
        from src.security.sanitizer import check_prompt_injection, validate_llm_mapping_output

        if not self._client:
            return None

        # Pre-call: check for prompt injection
        is_safe, reason = check_prompt_injection(user_prompt)
        if not is_safe:
            logger.warning("LLM call blocked: %s", reason)
            return None

        try:
            result = None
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
                result = json.loads(resp.choices[0].message.content)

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
                result = json.loads(content)

            # Post-call: validate output structure
            if result is not None:
                validation_warnings = validate_llm_mapping_output(result)
                if validation_warnings:
                    existing = result.get("warnings", [])
                    result["warnings"] = existing + validation_warnings

            return result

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
