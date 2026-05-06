"""Search client abstraction for ResearcherAgent."""

import logging
from typing import Any

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.schemas import SourceDocument

logger = logging.getLogger(__name__)


class SearchClient:
    """Provider-agnostic search client with a deterministic local fallback."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client: Any | None = None

        if not settings.tavily_api_key:
            return

        try:
            from tavily import TavilyClient  # type: ignore[import-not-found]
        except ImportError:
            logger.warning("tavily-python is not installed; falling back to local mock search.")
            return

        self.client = TavilyClient(api_key=settings.tavily_api_key)

    def search(self, query: str, max_results: int = 5) -> list[SourceDocument]:
        """Search for documents relevant to a query."""

        if self.client is None:
            return self._mock_search(query, max_results)

        try:
            response = self.client.search(query=query, max_results=max_results, search_depth="advanced")
        except Exception as exc:  # pragma: no cover - network/provider failure
            logger.warning("Tavily search failed; falling back to local mock search: %s", exc)
            return self._mock_search(query, max_results)

        documents = [
            SourceDocument(
                title=result.get("title") or "Untitled source",
                url=result.get("url"),
                snippet=result.get("content") or result.get("snippet") or "",
                metadata={"provider": "tavily", "score": result.get("score")},
            )
            for result in response.get("results", [])
        ]
        return documents[:max_results] or self._mock_search(query, max_results)

    def _mock_search(self, query: str, max_results: int) -> list[SourceDocument]:
        templates = [
            (
                "Effective agent design",
                "https://example.com/effective-agent-design",
                "Good multi-agent systems split work only when roles have distinct context, tools, or review criteria.",
            ),
            (
                "Research workflow evaluation",
                "https://example.com/research-workflow-evaluation",
                "Useful research assistants track sources, latency, cost, citation coverage, quality, and failure rate.",
            ),
            (
                "Supervisor routing patterns",
                "https://example.com/supervisor-routing-patterns",
                "A supervisor should route by missing state: collect evidence, analyze it, write the answer, then stop.",
            ),
            (
                "Guardrails for agent loops",
                "https://example.com/agent-loop-guardrails",
                "Max iterations, timeouts, retries, and fallback behavior prevent agent workflows from running forever.",
            ),
            (
                "Writing cited summaries",
                "https://example.com/writing-cited-summaries",
                "Final answers should make claims traceable to source snippets and call out weak or missing evidence.",
            ),
        ]
        return [
            SourceDocument(
                title=title,
                url=url,
                snippet=f"{snippet} Query focus: {query}",
                metadata={"provider": "mock"},
            )
            for title, url, snippet in templates[:max_results]
        ]
