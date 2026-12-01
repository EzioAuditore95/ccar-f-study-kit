# narrow_task_decomposition demo (job application screener, Hub & Spoke)

Three pairs of implementations of the same Hub & Spoke architecture, on
the same scenario and the same 4 sample candidates, to make one
architectural question concrete from two angles: **where exactly should
the boundary between spokes sit — whether that boundary is fixed in our
code or left for a coordinator to decide on its own?**

Scenario: a job application screener. A Hub (coordinator) is responsible
for **routing** and **aggregation**; independent spokes each own a single
judgment: `keyword_scanner` (are the required skills present?),
`deep_evaluator` (experience/seniority fit), `red_flag_detector`
(concerning signals).

- **`optimal.py` / `optimal_raw_api.py`** — spoke boundaries calibrated on
  the real unit of judgment. Routing and aggregation are plain Python code
  (`scoring.py`), not extra agent calls.
- **`too_narrow.py` / `too_narrow_raw_api.py`** — same idea, pushed too
  far on three specific boundaries: no real routing (fixed fan-out),
  `deep_evaluator` split into two spokes that can't see each other's
  reasoning, and the final aggregation delegated to a fifth spoke
  (`score_aggregator`) for a job that's pure arithmetic/thresholding.

A third pair takes a different axis entirely: instead of *us* deciding
the decomposition in Python, a **coordinator** decides it dynamically,
with a single generic `delegate_to_specialist(focus)` tool — and the only
thing that differs between the two scripts is the coordinator's own
system prompt.

- **`coordinator_weak_prompt.py` / `_raw_api.py`** — vague prompt, no
  guidance on how to decompose.
- **`coordinator_strong_prompt.py` / `_raw_api.py`** — same tools, same
  candidates, but the prompt makes the "decision dimension" criterion
  (skill fit / seniority fit / risk, evaluated whole, never split)
  explicit and operational. Shared mechanics for both live in
  `coordination_sdk.py` / `coordination_raw_api.py`.

See `CONCETTI.md` for the full write-up (in Italian), including why each
of the three "too narrow" boundaries is wrong, the official exam guide
mapping (`../exam-guide.pdf`, Domain 1 / Task Statement 1.6 "decomposition
strategies" and 1.2 "coordinator-subagent, hub-and-spoke"), and
candidate-by-candidate tables of the real (not just predicted) outcomes
for both comparisons.

## Setup

```bash
pip install -r requirements.txt
```

## Run — Claude Agent SDK versions

```bash
python3 optimal.py
python3 too_narrow.py
```

Auth: reuses whatever `claude` CLI session is already configured — no
`ANTHROPIC_API_KEY` needed if you're already logged in. **Verified
working end-to-end** against the real CLI session (`claude-agent-sdk`
installed in a dedicated venv): all 4 sample candidates, both scripts.
See `CONCETTI.md`, section 5, for the real log outcomes — including two
findings the design predicted (Giulia Conti's `experience_evaluator` /
`seniority_evaluator` contradiction) and one it didn't (Marco Bianchi's
final decision actually *changes* between versions, and
`seniority_evaluator` degenerates into a guess on Luca Ferri's resume,
which has no explicit job titles to go on).

## Run — raw API versions

```bash
export ANTHROPIC_API_KEY=<your key>
python3 optimal_raw_api.py
python3 too_narrow_raw_api.py
```

**Not run against the real API in this repository**: no
`ANTHROPIC_API_KEY` was available in this environment (same limitation
already noted in `multi_agent_orchestration_parallel/README.md`). Unlike
the SDK versions above, these remain unverified live — the expected
behavior is the same, by direct analogy (same prompts, same
`scoring.py::aggregate_score()`), but that's an inference, not a log.

## Run — dynamic coordinator versions (weak vs strong prompt)

```bash
python3 coordinator_weak_prompt.py
python3 coordinator_strong_prompt.py
```

Same auth as above (CLI session). **Verified working end-to-end** on all
4 candidates, both scripts. The real results (`CONCETTI.md`, sections
12-15) are more interesting than "weak prompt = worse": the weak prompt
didn't degenerate into one delegation per keyword as the design worried
it might, but it did fragment more than needed and land on the more
lenient decision for 2 of 4 candidates (Marco Bianchi, Giulia Conti) —
the exact same two candidates where `too_narrow.py` also diverged from
`optimal.py`. And, surprisingly, the strong prompt's total cost was
*higher*, not lower ($0.43 vs $0.37) — the longer instructions cost more
input tokens per turn than the saved delegations recovered, on this
sample size.

```bash
export ANTHROPIC_API_KEY=<your key>
python3 coordinator_weak_prompt_raw_api.py
python3 coordinator_strong_prompt_raw_api.py
```

Not run against the real API in this repository, same reason as above.

## What *was* verified, with zero API access

```bash
python3 test_optimal.py
```

`scoring.py::aggregate_score()` — the Hub's aggregation logic in the
optimal version — is plain Python with no dependency on Claude at all.
`test_optimal.py` runs 7 assertions against hand-built fixture inputs
(threshold cases: partial skills, "below" seniority with complete skills,
a "low"-severity red flag, etc.) with **zero external dependencies** —
not even `claude-agent-sdk`/`anthropic` need to be installed. All 7 pass.
This is itself the point of section 4 in `CONCETTI.md`: the too-narrow
version's `score_aggregator` (an LLM call) has no equivalent offline test
— verifying it would require an actual call to Claude, with no guarantee
the same input produces the same decision twice.

## Cost

Each candidate costs 1 call (optimal, hard skill-gap case) to 5 calls
(too_narrow, always) on `claude-haiku-4-5`. Measured on the real run of
all 4 sample candidates: **$0.28** total for `optimal.py` vs **$0.49**
for `too_narrow.py` — +75%, consistent with the extra calls.

For the dynamic coordinator pair, on the same 4 candidates: **$0.37**
(weak prompt) vs **$0.43** (strong prompt) — the strong prompt's longer
instructions cost more than its fewer delegations saved, here.

## What to look at

- `optimal.py`, `route_and_screen()` vs `too_narrow.py`,
  `screen_candidate()` — the routing decision as plain code
  (`if skills_ratio < 0.5`) vs. a fixed fan-out that always makes 5 calls
  regardless of how obvious the answer already is after the first one
  (`CONCETTI.md`, section 2).
- `optimal.py`, `deep_evaluator()` vs `too_narrow.py`,
  `experience_evaluator()` + `seniority_evaluator()` — one coherent
  judgment vs. two isolated ones that can contradict each other on a
  candidate with a misleading job title (`CONCETTI.md`, section 3).
- `scoring.py` vs `too_narrow.py`'s `score_aggregator()` — deterministic,
  offline-testable code vs. an LLM call for a mechanical combination step
  (`CONCETTI.md`, section 4).
- `test_optimal.py` — run it; no API key needed.
- `CONCETTI.md`, section 5 — the real log outcomes, including Marco
  Bianchi's final decision changing between versions (not just the call
  count) and `seniority_evaluator`'s degenerate answer on a resume with
  no job titles to isolate.
- `coordinator_weak_prompt.py` vs `coordinator_strong_prompt.py` — same
  architecture (one generic tool), only the system prompt differs; the
  literal `focus` strings the coordinator chooses for each delegation are
  printed in the output, so you can watch the decomposition happen
  (`CONCETTI.md`, sections 10-15).
- `CONCETTI.md`, section 13-14 — the same two candidates (Marco Bianchi,
  Giulia Conti) flip decisions under a weak coordinator prompt as under
  the too-narrow *architecture* — and the strong prompt converges toward
  `optimal.py`'s deterministic decisions more often than the weak one.
