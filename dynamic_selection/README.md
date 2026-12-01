# dynamic_selection demo (job application screener — pipeline chosen per input)

Same use case as `../narrow_task_decomposition/` (same job, same 4
candidates, same three spokes), different question: instead of running a
fixed pipeline, a **selector** (one Claude call) reads the resume and
picks the best of 5 pre-built pipelines; only that one runs.

- `pipelines.py` — catalog (`skills_triage`, `skills_seniority`,
  `risk_first`, `skills_first_gated`, `full_screening`), executor, early
  stop, escalation. Pure Python, shared by both implementations.
- `scoring.py` — aggregation that declares what was *not* assessed.
- `dynamic_selection.py` — Claude Agent SDK version.
- `dynamic_selection_raw_api.py` — raw Anthropic API twin.
- `test_pipelines.py` — 18 offline checks, no API, no dependencies.

See `CONCETTI.md` (Italian) for the write-up.

## Run

```bash
pip install -r requirements.txt
python3 test_pipelines.py              # offline, no auth needed
python3 dynamic_selection.py           # SDK: reuses the logged-in `claude` CLI
export ANTHROPIC_API_KEY=<your key>
python3 dynamic_selection_raw_api.py   # raw API
```

## Verified vs not

- **Verified live**: `dynamic_selection.py` on all 4 candidates (10 calls,
  ~$0.32 on `claude-haiku-4-5`). Selector picks: Elena/Giulia →
  `skills_seniority`, Marco → `skills_triage`, Luca → `risk_first`.
- **Verified offline**: catalog, executor, early stop, escalation,
  aggregation (`test_pipelines.py`, 18/18).
- **Not verified live**: `dynamic_selection_raw_api.py` (no
  `ANTHROPIC_API_KEY` here; only wiring checked with a fake client) and
  the escalation path (never triggered in the live run).
