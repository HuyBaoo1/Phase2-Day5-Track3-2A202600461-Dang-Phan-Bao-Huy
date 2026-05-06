"""Researcher agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.search_client import SearchClient


class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = "researcher"

    def __init__(self, search_client: SearchClient | None = None) -> None:
        self.search_client = search_client or SearchClient()

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.sources` and `state.research_notes`."""

        sources = self.search_client.search(state.request.query, state.request.max_sources)
        state.sources = sources

        if not sources:
            note = "No sources found. Continue with clearly marked uncertainty."
            state.errors.append("researcher:no_sources")
        else:
            note_lines = [
                f"[{index}] {source.title}: {source.snippet}"
                for index, source in enumerate(sources, start=1)
            ]
            note = "\n".join(note_lines)

        state.research_notes = note
        state.add_trace_event(self.name, {"source_count": len(sources)})
        state.agent_results.append(
            AgentResult(
                agent=AgentName.RESEARCHER,
                content=note,
                metadata={"source_count": len(sources)},
            )
        )
        return state
