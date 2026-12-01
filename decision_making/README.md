# decision_making demo (routing vs model-driven)

Two patterns for the same scenario (customer support ticket triage), each
with an Agent SDK + raw API twin:

- **Routing** (`code_driven_example.py` / `code_driven_example_raw_api.py`):
  Claude only *classifies* a ticket (category, urgency, sentiment) via
  structured output; a separate, fully deterministic Python module
  (`decision_tree.py`) — not Claude — decides what action to take, using a
  hardcoded if/elif decision tree.
- **Model-driven** (`model_driven_example.py` /
  `model_driven_example_raw_api.py`): Claude gets the raw ticket text and
  decides the action itself, by calling one of eight action tools (the same
  eight actions `decision_tree.py` can reach) — a real, small agentic loop.

See `CONCETTI.md` for the full write-up (in Italian), and the official exam
guide (`../exam-guide.pdf`), Domain 1 / Task Statement 1.1 (this task's
whole point — the routing-vs-model-driven distinction — is named explicitly
there) and Domain 4 / Task Statement 4.3, for the certification concepts
this maps to.

## Setup

```bash
pip install -r requirements.txt
```

## Run — decision tree in isolation (no API calls)

```bash
python3 decision_tree.py
```

Runs the routing logic against 4 hardcoded classifications, with no network
call and no dependency on `claude_agent_sdk`/`anthropic` at all.

## Run — Claude Agent SDK version

```bash
python3 code_driven_example.py
```

Auth: reuses whatever `claude` CLI session is already configured (same as
`stop_reason/weather_example.py`) — no `ANTHROPIC_API_KEY` needed if you're
already logged in.

Classifies 4 sample tickets (one per branch of `decision_tree.py`) using
`ClaudeAgentOptions(output_format=...)` — no custom tool, no MCP server,
no agentic loop.

## Run — raw API version (`code_driven_example_raw_api.py`)

```bash
export ANTHROPIC_API_KEY=<your key>
python3 code_driven_example_raw_api.py
```

Same 4 tickets, same decision tree — but the classification is obtained via
a forced tool call (`tool_choice={"type": "tool", "name": "classify_ticket"}`),
the mechanism described in the exam guide's Domain 4, Task Statement 4.3.
Unlike `weather_example_raw_api.py`, the tool is never actually "executed":
only its `input` is read, and no `tool_result` is ever sent back.

## Run — model-driven, Claude Agent SDK version (`model_driven_example.py`)

```bash
python3 model_driven_example.py
```

Same auth as `code_driven_example.py` (reuses the `claude` CLI session).
Claude gets the raw ticket text and picks, itself, one of eight action tools
(`escalate_to_billing_lead`, `standard_billing_queue`, ...) — a real
`tool_use` -> execution -> `tool_result` round trip via
`create_sdk_mcp_server`, same mechanism as `stop_reason/weather_example.py`.

## Run — model-driven, raw API version (`model_driven_example_raw_api.py`)

```bash
export ANTHROPIC_API_KEY=<your key>
python3 model_driven_example_raw_api.py
```

Same 4 tickets, same eight action tools — but `tool_choice={"type": "auto"}`
here, not forced: Claude genuinely chooses which of the eight tools to call
based on the ticket text. Direct contrast with
`code_driven_example_raw_api.py`'s forced `tool_choice`. Needs a manual
agentic loop (like `weather_example_raw_api.py`), because the chosen tool
is actually executed and its result sent back.

## Cost

Each run makes 4 small calls on `claude-haiku-4-5` — a few cents at most
(the model-driven scripts make slightly more calls per ticket than the
routing ones, since they also need a tool-execution round trip).

## What to look at

- `decision_tree.py` — the routing pattern's actual concept: a hardcoded
  decision tree consuming a classification, with zero Claude involvement.
- `code_driven_example.py` / `code_driven_example_raw_api.py` — two
  different, both legitimate mechanisms for getting *guaranteed* structured
  output out of Claude: `output_format` (Agent SDK) vs forced `tool_choice`
  (raw API). See `CONCETTI.md` section 8 for why the SDK has no equivalent
  to forced `tool_choice`.
- `model_driven_example.py` / `model_driven_example_raw_api.py` — the
  opposite pattern: Claude picks the action itself, from eight tools. See
  `CONCETTI.md` section 14 for a direct routing-vs-model-driven comparison
  table.
