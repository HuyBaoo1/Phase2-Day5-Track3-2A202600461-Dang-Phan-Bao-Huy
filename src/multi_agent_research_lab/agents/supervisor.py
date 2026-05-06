"""Supervisor / router skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class SupervisorAgent(BaseAgent):
    """Decides which worker should run next and when to stop."""

    name = "supervisor"

    def run(self, state: ResearchState) -> ResearchState:
        """Update `state.route_history` with the next route."""

        settings = get_settings()
        if state.iteration >= settings.max_iterations:
            next_route = "done"
            reason = "max_iterations_reached"
        elif not state.research_notes:
            next_route = "researcher"
            reason = "research_notes_missing"
        elif not state.analysis_notes:
            next_route = "analyst"
            reason = "analysis_notes_missing"
        elif not state.final_answer:
            next_route = "writer"
            reason = "final_answer_missing"
        else:
            next_route = "done"
            reason = "workflow_complete"

        state.record_route(next_route)
        state.add_trace_event(self.name, {"next_route": next_route, "reason": reason})
        state.agent_results.append(
            AgentResult(
                agent=AgentName.SUPERVISOR,
                content=f"Route selected: {next_route}",
                metadata={"reason": reason},
            )
        )
        return state
