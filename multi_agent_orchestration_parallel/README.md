# multi_agent_orchestration_parallel demo (decompose → route → aggregate)

Fourth orchestration pattern in this repository, after `decision_making/`
(routing vs model-driven, single agent) and `coordinator_agent_basic/`
(coordinator delegating ONE ticket to ONE subagent). This task makes three
steps explicit as separate, inspectable functions — instead of leaving
them implicit inside a single agent's reasoning:

1. **`decompose()`** — reads the raw customer request and identifies which
   independent information domains it actually needs (zero, one, or
   several among pricing/specs/reviews/shipping), via structured output.
2. **`route_and_execute()`** — plain Python code (not another prompt)
   decides the execution shape based on how many domains were found:
   answer directly (0), run a single worker (1), or run several workers
   **in parallel** (2+, since domains are independent) — and runs it.
3. **`aggregate()`** — combines whatever worker results came back (0, 1,
   or N) into one coherent reply for the customer.

See `CONCETTI.md` for the full write-up (in Italian), including why the
previous two patterns in this repo did *not* cleanly separate these three
steps, and the official exam guide (`../exam-guide.pdf`), Domain 1 / Task
Statement 1.2-1.3 (parallel subagent spawning + result aggregation) and
1.6 (task decomposition), for the certification concepts this maps to.

Two scripts, same pattern:

- `main.py` — Claude Agent SDK: each worker is an independent `query()`
  session (not the built-in `Agent` tool / `AgentDefinition` used in
  `coordinator_agent_basic/`), run concurrently with `asyncio.gather`.
- `main_raw_api.py` — raw `anthropic` package, using `AsyncAnthropic` (the
  first async raw-API script in this repo — required for real
  concurrency, see `CONCETTI.md` section 9).

## Setup

```bash
pip install -r requirements.txt
```

## Run — Claude Agent SDK version

```bash
python3 main.py
```

Auth: reuses whatever `claude` CLI session is already configured — no
`ANTHROPIC_API_KEY` needed if you're already logged in. Verified working
end-to-end against the real CLI session while developing this task, all
four sample requests (0/1/2/4-domain branches).

## Run — raw API version (`main_raw_api.py`)

```bash
export ANTHROPIC_API_KEY=<your key>
python3 main_raw_api.py
```

**Not run against the real API in this repository**: no `ANTHROPIC_API_KEY`
was available in the environment this script was written in. The wiring —
including that `asyncio.gather` actually produces concurrent execution,
not just concurrent-looking code — was validated with a mocked
`AsyncAnthropic` client with artificial per-call latency (no network
calls): 4 workers × 2 calls × 0.3s completed in ~0.6s total, not the ~2.4s
sequential execution would take. See `CONCETTI.md`, section 9.

## A note on reliability

Running `main.py` against the real API surfaced one real bug, not just a
hypothetical: `DECOMPOSE_OPTIONS` originally used `max_turns=1` (by
analogy with `decision_making/code_driven_example.py`). The engine's
internal `output_format` mechanism (the `StructuredOutput` tool, already
noted as sometimes needing 2 turns in `decision_making/CONCETTI.md`,
section 8) hit that cap on the empty-domains request and raised a hard
`ResultError: Reached maximum number of turns (1)` — not a graceful empty
result. Raising `max_turns` to 2 fixed it permanently. See `CONCETTI.md`,
section 7.

## Cost

Each request costs one `decompose()` call, 0-N worker calls, and one
`aggregate()` call — more than `coordinator_agent_basic/` on requests
needing multiple domains, but each individual call is small and on
`claude-haiku-4-5`. Still a few cents at most per run of all 4 sample
requests.

## What to look at

- `main.py` / `main_raw_api.py`, `route_and_execute()` — the routing
  decision as plain code (`if not domains / elif len == 1 / else`), the
  direct answer to "can these three phases be told apart in the code?"
- `main.py`, `run_domain_worker()` + `asyncio.gather` — parallel
  subagents *without* the SDK's built-in `Agent` tool, and why that's a
  deliberate, justified choice here (see `CONCETTI.md`, section 5).
- The `logs/` directory after a `main.py` run — domain tool calls for a
  multi-domain request land within about a second of each other,
  concrete proof of real concurrency, not just `asyncio.gather` syntax.
- `main_raw_api.py`, `anthropic.AsyncAnthropic` — the first async raw-API
  script in this repo, and why a sync client would silently defeat the
  whole point of this task.
