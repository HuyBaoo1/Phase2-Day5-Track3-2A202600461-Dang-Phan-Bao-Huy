"""Writer agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class WriterAgent(BaseAgent):
    """Produces final answer from research and analysis notes."""

    name = "writer"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.final_answer`."""

        citations = [
            f"[{index}] {source.title} ({source.url or 'local source'})"
            for index, source in enumerate(state.sources, start=1)
        ]
        citation_text = "\n".join(citations) if citations else "No citations available."

        answer = (
            f"Research question: {state.request.query}\n\n"
            "Summary:\n"
            "A practical multi-agent research system uses a supervisor to route work through "
            "specialized agents: a researcher gathers sources, an analyst turns evidence into "
            "claims and caveats, and a writer produces the final response. This separation is "
            "most useful when the task needs evidence collection, reasoning, synthesis, and "
            "review to be debugged independently.\n\n"
            "Recommended implementation:\n"
            "1. Start with a single-agent baseline so you have a simple comparison point.\n"
            "2. Add a supervisor that routes by missing state, not by vague intent.\n"
            "3. Store sources, research notes, analysis notes, final answer, route history, "
            "errors, and trace events in one shared state object.\n"
            "4. Enforce max iterations and fallback behavior before adding real provider calls.\n"
            "5. Benchmark latency, estimated cost, quality, citation coverage, and failure rate.\n\n"
            f"Analysis notes:\n{state.analysis_notes or 'No analysis notes were produced.'}\n\n"
            f"Sources:\n{citation_text}"
        )

        state.final_answer = answer
        state.add_trace_event(self.name, {"answer_chars": len(answer), "citation_count": len(citations)})
        state.agent_results.append(
            AgentResult(
                agent=AgentName.WRITER,
                content=answer,
                metadata={"citation_count": len(citations)},
            )
        )
        return state
