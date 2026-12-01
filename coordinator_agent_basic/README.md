# coordinator_agent_basic demo (coordinator delegating to subagents)

Third pattern for the same scenario as `decision_making/` (customer
support ticket triage, same 4 sample tickets, same 8 final actions), this
time using the **coordinator-subagent** pattern:

- A **coordinator** reads the raw ticket and decides only which ONE
  specialized subagent should handle it (`billing_agent`,
  `technical_agent`, `account_agent`, `general_agent`) — it never decides
  the action itself, and it never calls an action tool directly.
- The **chosen subagent** (defined with `AgentDefinition`, invoked by the
  coordinator through the built-in `Agent` tool) receives the ticket and
  picks the action itself, from its own small, focused subset of 2-3
  tools — the same kind of choice `model_driven_example.py` makes with
  all 8 tools at once, but here scoped per specialist.

See `CONCETTI.md` for the full write-up (in Italian), including a
concrete comparison table against `decision_making/`'s two patterns, and
the official exam guide (`../exam-guide.pdf`), Domain 1 / Task Statement
1.2-1.3, for the certification concepts this maps to.

Two scripts, same pattern:

- `main.py` — Claude Agent SDK: `AgentDefinition`, the built-in `Agent`
  tool, `can_use_tool`.
- `main_raw_api.py` — raw `anthropic` package: the coordinator's delegation
  is a hand-written tool call, and the chosen subagent is a second,
  independent agentic loop our own code runs — no built-in `Agent` tool, no
  async task/notification cycle. See `CONCETTI.md`, section 9, for why this
  turned out to be possible (an earlier version of this doc assumed it
  wasn't) and, on one specific point (tool visibility), simpler than the
  SDK version.

## Setup

```bash
pip install -r requirements.txt
```

## Run — Claude Agent SDK version

```bash
python3 main.py
```

Auth: reuses whatever `claude` CLI session is already configured — no
`ANTHROPIC_API_KEY` needed if you're already logged in.

## Run — raw API version (`main_raw_api.py`)

```bash
export ANTHROPIC_API_KEY=<your key>
python3 main_raw_api.py
```

**Not run against the real API in this repository**: no `ANTHROPIC_API_KEY`
was available in the environment this script was written in. The wiring
(`decide()` calling `run_subagent()`, which tools reach which call) was
validated with a mocked `anthropic.Anthropic` client (no network calls),
not with a live run — see `CONCETTI.md`, section 9, for what that does and
doesn't prove. Both models default to `claude-haiku-4-5`; if the
coordinator turns out to be unreliable in practice, raising
`MODEL_COORDINATOR` is the natural fix, same as in `main.py`.

## A note on reliability

This task's most interesting finding came from actually running the
script, not just writing it (see `CONCETTI.md`, sections 6-7):

- Putting the action tools in the coordinator's own `allowed_tools` (to
  make them reachable by subagents) also lets the coordinator call them
  **directly**, bypassing delegation entirely — verified empirically. The
  real fix is a `can_use_tool` permission callback keyed on
  `ToolPermissionContext.agent_id`, not `allowed_tools`.
- A cheap/fast model (`claude-haiku-4-5`) as coordinator was unreliable at
  *recovering* once a direct tool call gets denied — it would either retry
  the same wrong tool or just describe the action in text without ever
  calling `Agent` (a direct instance of the exam guide's anti-pattern:
  "checking for assistant text content as a completion indicator"). Using
  `claude-sonnet-5` for the coordinator (keeping haiku for the narrow-scope
  subagents) fixed this in testing.

If you see `Agent is disabled for this session, in subagents as well as
here` when running `main.py`, that's a platform-side safety limit on
subagent-spawning depth/rate for the current CLI session (observed
repeatedly while developing this task, running the script many times in a
row from inside another already-agentic Claude Code session) — not a bug
in this code. Wait a bit and retry, ideally from a plain terminal. This
does not apply to `main_raw_api.py`, which talks to the Anthropic API
directly and never touches the `claude` CLI subprocess.

## Cost

`main.py`: each ticket costs more than in `decision_making/` — one
coordinator call (sonnet) plus one subagent call (haiku), versus a single
haiku call there. Still small (well under a dollar for all 4 tickets), but
worth knowing — the coordinator-subagent pattern trades latency/cost for a
smaller, more focused context per agent. `main_raw_api.py` defaults to
haiku for both levels, so it should be cheaper per ticket — unverified
here (no API key available), see above.

## What to look at

- `main.py`, `SUBAGENTS` — four `AgentDefinition`s, one per category, each
  with its own prompt and its own small tool subset.
- `main.py`, `_can_use_tool` — the actual enforcement mechanism that makes
  delegation mandatory, not just a suggestion in the prompt.
- `main.py`, `decide()` — how to tell a coordinator-level tool call apart
  from a subagent-level one in the message stream (`parent_tool_use_id`).
- `shared/message_logger.py` — extended in this task with logging for the
  async subagent lifecycle (`TaskStartedMessage`, `TaskNotificationMessage`,
  ...), reused by any future task that spawns subagents.
- `main_raw_api.py`, `DELEGATION_TOOLS` — four empty-schema tools, the raw
  equivalent of the built-in `Agent` tool.
- `main_raw_api.py`, `decide()` / `run_subagent()` — delegation as one
  Python function calling another, instead of a tool the engine executes
  asynchronously; and why the coordinator here structurally cannot see or
  call an action tool, without needing anything like `can_use_tool`.
