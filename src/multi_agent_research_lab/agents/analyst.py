"""Analyst agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class AnalystAgent(BaseAgent):
    """Turns research notes into structured insights."""

    name = "analyst"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.analysis_notes`."""

        source_count = len(state.sources)
        claims = [
            "Use separate agents when the task benefits from distinct responsibilities.",
            "Keep shared state explicit so handoffs are inspectable and testable.",
            "Guardrails such as max iterations, fallback, and tracing are required for reliability.",
            "Benchmarking should compare latency, cost, quality, citation coverage, and failures.",
        ]

        evidence = "strong enough for a lab demo" if source_count >= 3 else "limited; add real search results for production"
        analysis = "\n".join(
            [
                f"Audience: {state.request.audience}",
                f"Evidence level: {evidence}.",
                "Key claims:",
                *[f"- {claim}" for claim in claims],
                "Risk: mock or low-quality sources can make the final answer sound more certain than the evidence supports.",
            ]
        )

        state.analysis_notes = analysis
        state.add_trace_event(self.name, {"claim_count": len(claims), "source_count": source_count})
        state.agent_results.append(
            AgentResult(
                agent=AgentName.ANALYST,
                content=analysis,
                metadata={"claim_count": len(claims), "source_count": source_count},
            )
        )
        return state
