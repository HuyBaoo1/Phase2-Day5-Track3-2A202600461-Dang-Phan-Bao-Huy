"""Benchmark skeleton for single-agent vs multi-agent."""

from time import perf_counter
from typing import Callable

from multi_agent_research_lab.core.schemas import BenchmarkMetrics
from multi_agent_research_lab.core.state import ResearchState


Runner = Callable[[str], ResearchState]


def run_benchmark(run_name: str, query: str, runner: Runner) -> tuple[ResearchState, BenchmarkMetrics]:
    """Measure latency and derive lightweight benchmark metrics."""

    started = perf_counter()
    state = runner(query)
    latency = perf_counter() - started
    cost = sum(
        result.metadata.get("cost_usd", 0.0)
        for result in state.agent_results
        if isinstance(result.metadata.get("cost_usd", 0.0), (int, float))
    )
    citation_coverage = _citation_coverage(state)
    metrics = BenchmarkMetrics(
        run_name=run_name,
        latency_seconds=latency,
        estimated_cost_usd=cost,
        quality_score=_heuristic_quality_score(state, citation_coverage),
        citation_coverage=citation_coverage,
        failure_rate=1.0 if state.errors else 0.0,
        notes="; ".join(state.errors) if state.errors else "completed",
    )
    return state, metrics


def _citation_coverage(state: ResearchState) -> float:
    if not state.sources:
        return 0.0
    final_answer = state.final_answer or ""
    cited = sum(1 for index, _source in enumerate(state.sources, start=1) if f"[{index}]" in final_answer)
    return cited / len(state.sources)


def _heuristic_quality_score(state: ResearchState, citation_coverage: float) -> float:
    score = 0.0
    score += 2.0 if state.research_notes else 0.0
    score += 2.0 if state.analysis_notes else 0.0
    score += 2.0 if state.final_answer else 0.0
    score += min(2.0, len(state.sources) * 0.4)
    score += citation_coverage * 2.0
    if state.errors:
        score -= 1.0
    return max(0.0, min(10.0, score))
