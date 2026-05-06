# Design Template

## Problem

Build a research assistant that receives a long-form query, gathers relevant source snippets,
extracts evidence-backed claims, and writes a final answer with citations and caveats.

## Why Multi-Agent?

A single agent can answer quickly, but it mixes searching, reasoning, writing, and review in one
place. The multi-agent workflow is easier to debug because each role has a narrow responsibility
and every handoff is recorded in shared state.

## Agent Roles

| Agent | Responsibility | Input | Output | Failure mode |
|---|---|---|---|---|
| Supervisor | Route to the next missing step | Shared `ResearchState` | Route: researcher, analyst, writer, or done | Infinite loop if max iterations are missing |
| Researcher | Collect sources and summarize snippets | Query and max source count | `sources`, `research_notes` | No or low-quality sources |
| Analyst | Extract claims, caveats, and evidence level | Research notes and sources | `analysis_notes` | Overconfident analysis from weak evidence |
| Writer | Synthesize the final cited response | Query, research notes, analysis notes, sources | `final_answer` | Missing citations or unclear caveats |

## Shared State

- `request`: the original query, audience, and source limit.
- `iteration`: number of supervisor routing decisions.
- `route_history`: ordered route log for debugging.
- `sources`: source documents gathered by the researcher.
- `research_notes`: concise evidence notes.
- `analysis_notes`: claims, caveats, and evidence assessment.
- `final_answer`: user-facing answer.
- `agent_results`: structured output from each agent.
- `trace`: workflow events and useful metadata.
- `errors`: recoverable failures or guardrail hits.

## Routing Policy

```text
supervisor
  -> researcher if research_notes is missing
  -> analyst if analysis_notes is missing
  -> writer if final_answer is missing
  -> done when final_answer exists or max_iterations is reached
```

## Guardrails

- Max iterations: `Settings.max_iterations`, default `6`.
- Timeout: provider calls use short SDK timeouts when available.
- Retry: external provider calls fall back to deterministic local behavior.
- Fallback: mock search and local LLM response keep the lab runnable without API keys.
- Validation: Pydantic schemas validate query length, source count, and benchmark bounds.

## Benchmark Plan

| Query | Metric | Expected outcome |
|---|---|---|
| Explain multi-agent systems | Latency | Multi-agent is slower but more traceable |
| Research GraphRAG state-of-the-art | Citation coverage | Multi-agent includes citations from collected sources |
| Compare single vs multi-agent workflow | Quality score | Multi-agent scores higher on evidence and structure |
