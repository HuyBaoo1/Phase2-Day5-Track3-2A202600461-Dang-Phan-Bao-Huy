# Lab Guide: Multi-Agent Research System

## Scenario

Ban can xay dung mot research assistant co the nhan cau hoi dai, tim thong tin,
phan tich va viet cau tra loi cuoi cung. Lab so sanh hai cach lam:

1. Single-agent baseline: mot agent lam toan bo.
2. Multi-agent workflow: Supervisor dieu phoi Researcher, Analyst, Writer.

## Quy Tac Quan Trong

- Khong them agent neu khong co ly do ro rang.
- Moi agent phai co responsibility rieng.
- Shared state phai du ro de debug.
- Phai co trace hoac log cho tung buoc.
- Phai benchmark, khong chi nhin output bang cam tinh.

## Milestone 1: Baseline

File chinh:

- `src/multi_agent_research_lab/cli.py`
- `src/multi_agent_research_lab/services/llm_client.py`

Trang thai hien tai: baseline da dung `LLMClient`. Neu khong co `OPENAI_API_KEY`, client tra ve
local fallback de project van chay duoc.

## Milestone 2: Supervisor

File chinh:

- `src/multi_agent_research_lab/agents/supervisor.py`
- `src/multi_agent_research_lab/graph/workflow.py`

Routing policy hien tai:

- Thieu `research_notes` thi goi Researcher.
- Thieu `analysis_notes` thi goi Analyst.
- Thieu `final_answer` thi goi Writer.
- Da co final answer hoac cham `max_iterations` thi stop.

## Milestone 3: Worker Agents

File chinh:

- `agents/researcher.py`
- `agents/analyst.py`
- `agents/writer.py`

Trang thai hien tai:

- Researcher thu thap source bang Tavily neu co key, neu khong dung mock search.
- Analyst tao claims, evidence level va risk.
- Writer tong hop final answer kem citations.

## Milestone 4: Trace Va Benchmark

File chinh:

- `observability/tracing.py`
- `evaluation/benchmark.py`
- `evaluation/report.py`
- `scripts/run_benchmark.py`

Benchmark toi thieu:

| Metric | Cach do |
|---|---|
| Latency | Wall-clock time |
| Cost | Estimated provider cost, mock fallback la `0.0` |
| Quality | Heuristic score 0-10 |
| Citation coverage | So source duoc cite / tong source |
| Failure rate | Co loi trong `state.errors` hay khong |

## Exit Ticket

Moi nhom tra loi 2 cau:

1. Case nao nen dung multi-agent? Vi sao?
2. Case nao khong nen dung multi-agent? Vi sao?
