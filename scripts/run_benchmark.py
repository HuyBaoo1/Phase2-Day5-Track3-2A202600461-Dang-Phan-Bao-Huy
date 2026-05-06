"""Generate a local benchmark report for baseline and multi-agent runs."""

from pathlib import Path

from multi_agent_research_lab.core.schemas import ResearchQuery
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.evaluation.benchmark import run_benchmark
from multi_agent_research_lab.evaluation.report import render_markdown_report
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.services.llm_client import LLMClient


def baseline_runner(query: str) -> ResearchState:
    state = ResearchState(request=ResearchQuery(query=query))
    response = LLMClient().complete(
        system_prompt="You are a concise single-agent research baseline.",
        user_prompt=query,
    )
    state.final_answer = response.content
    return state


def multi_agent_runner(query: str) -> ResearchState:
    state = ResearchState(request=ResearchQuery(query=query))
    return MultiAgentWorkflow().run(state)


def main() -> None:
    query = "Research GraphRAG state-of-the-art and write a short summary"
    _baseline_state, baseline_metrics = run_benchmark("baseline", query, baseline_runner)
    _multi_state, multi_metrics = run_benchmark("multi-agent", query, multi_agent_runner)

    report = render_markdown_report([baseline_metrics, multi_metrics])
    output_path = Path("reports") / "benchmark_report.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
