"""LangGraph workflow skeleton."""

from multi_agent_research_lab.agents import AnalystAgent, ResearcherAgent, SupervisorAgent, WriterAgent
from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.observability.tracing import trace_span


class MultiAgentWorkflow:
    """Builds and runs the multi-agent graph.

    Keep orchestration here; keep agent internals in `agents/`.
    """

    def __init__(
        self,
        supervisor: SupervisorAgent | None = None,
        researcher: ResearcherAgent | None = None,
        analyst: AnalystAgent | None = None,
        writer: WriterAgent | None = None,
    ) -> None:
        self.supervisor = supervisor or SupervisorAgent()
        self.agents = {
            "researcher": researcher or ResearcherAgent(),
            "analyst": analyst or AnalystAgent(),
            "writer": writer or WriterAgent(),
        }

    def build(self) -> object:
        """Return a lightweight graph description.

        The lab can swap this method for a real LangGraph `StateGraph` later. Keeping the
        default dependency-free makes the repository runnable on day one.
        """

        return {
            "nodes": ["supervisor", "researcher", "analyst", "writer"],
            "edges": {
                "supervisor": ["researcher", "analyst", "writer", "done"],
                "researcher": ["supervisor"],
                "analyst": ["supervisor"],
                "writer": ["supervisor"],
            },
        }

    def run(self, state: ResearchState) -> ResearchState:
        """Execute the graph and return final state."""

        settings = get_settings()
        self.build()

        with trace_span("multi_agent_workflow", {"query": state.request.query}) as span:
            while state.iteration < settings.max_iterations:
                state = self.supervisor.run(state)
                next_route = state.route_history[-1]
                if next_route == "done":
                    break

                agent = self.agents.get(next_route)
                if agent is None:
                    state.errors.append(f"unknown_route:{next_route}")
                    state.add_trace_event("workflow_error", {"unknown_route": next_route})
                    break

                state = agent.run(state)
            else:
                state.errors.append("workflow:max_iterations_reached")

        state.add_trace_event("workflow", {"duration_seconds": span["duration_seconds"], "errors": state.errors})
        return state
