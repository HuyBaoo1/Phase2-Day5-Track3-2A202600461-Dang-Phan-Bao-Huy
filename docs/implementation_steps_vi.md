# Huong Dan Tung Buoc Lam Project

## 1. Hieu yeu cau

Project nay yeu cau xay mot research assistant theo hai cach:

- Single-agent baseline: mot agent tu tra loi toan bo query.
- Multi-agent workflow: Supervisor dieu phoi Researcher, Analyst, Writer.

Deliverable can co:

- Repo chay duoc.
- Trace hoac log the hien agent nao lam gi.
- `reports/benchmark_report.md` so sanh baseline va multi-agent.
- Mo ta failure mode va cach fix.

## 2. Cai moi truong

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Neu muon dung provider that:

```powershell
pip install openai tavily-python
```

Sau do dien `.env`:

```text
OPENAI_API_KEY=...
TAVILY_API_KEY=...
```

Ban hien co the chay khong can key vi project da co mock fallback.

## 3. Chay test

```powershell
pytest
```

Neu test pass, skeleton da hop le va cac schema co the import duoc.

## 4. Chay baseline

```powershell
python -m multi_agent_research_lab.cli baseline --query "Explain multi-agent systems"
```

Baseline dung `LLMClient`. Khi khong co key, no tra ve local fallback de ban van demo duoc.

## 5. Chay multi-agent

```powershell
python -m multi_agent_research_lab.cli multi-agent --query "Research GraphRAG state-of-the-art"
```

Luot chay dung flow:

1. Supervisor thay thieu `research_notes`, route sang Researcher.
2. Researcher lay source bang Tavily neu co key, neu khong dung mock search.
3. Supervisor thay thieu `analysis_notes`, route sang Analyst.
4. Analyst rut claims, evidence level, risk.
5. Supervisor thay thieu `final_answer`, route sang Writer.
6. Writer viet cau tra loi co citations.
7. Supervisor route `done`.

## 6. Tao benchmark report

Dung `evaluation.run_benchmark` de do latency, quality score, citation coverage va failure rate.
Sau do render bang `render_markdown_report` va ghi vao `reports/benchmark_report.md`.

## 7. Mo rong de nop bai tot hon

- Thay mock search bang Tavily that.
- Thay local LLM fallback bang OpenAI call.
- Them CriticAgent vao workflow neu muon bonus fact-check.
- Luu trace ra JSON trong `reports/`.
- Viet benchmark voi nhieu query va them review thu cong theo rubric.
