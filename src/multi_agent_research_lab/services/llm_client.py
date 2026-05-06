"""LLM client abstraction.

Agents depend on this interface instead of importing a provider SDK directly. By
default it returns deterministic local responses so the lab can run without keys.
"""

import logging
from dataclasses import dataclass
from typing import Any

from multi_agent_research_lab.core.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


class LLMClient:
    """Provider-agnostic LLM client with OpenAI support and local fallback."""

    def __init__(self, model_name: str | None = None, temperature: float = 0.0) -> None:
        settings = get_settings()
        self.model_name = model_name or settings.openai_model
        self.temperature = temperature
        self.client: Any | None = None

        if not settings.openai_api_key:
            return

        try:
            from openai import OpenAI  # type: ignore[import-not-found]
        except ImportError:
            logger.warning("openai is not installed; falling back to deterministic local LLM.")
            return

        self.client = OpenAI(api_key=settings.openai_api_key)

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a model completion."""

        if self.client is None:
            return self._mock_complete(system_prompt, user_prompt)

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                timeout=30.0,
            )
        except Exception as exc:  # pragma: no cover - provider failure
            logger.warning("OpenAI completion failed; falling back to local response: %s", exc)
            return self._mock_complete(system_prompt, user_prompt)

        content = response.choices[0].message.content or ""
        usage = response.usage
        input_tokens = usage.prompt_tokens if usage else None
        output_tokens = usage.completion_tokens if usage else None
        cost_usd = self._estimate_cost(input_tokens or 0, output_tokens or 0)
        return LLMResponse(content=content, input_tokens=input_tokens, output_tokens=output_tokens, cost_usd=cost_usd)

    def _mock_complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        words = (system_prompt + " " + user_prompt).split()
        focus = " ".join(user_prompt.split()[:18])
        content = (
            "Local LLM fallback response. "
            f"Task focus: {focus}. "
            "Use provider credentials for a model-generated answer."
        )
        return LLMResponse(content=content, input_tokens=len(words), output_tokens=len(content.split()), cost_usd=0.0)

    def _estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        input_cost = input_tokens / 1_000_000 * 0.150
        output_cost = output_tokens / 1_000_000 * 0.600
        return input_cost + output_cost
