# stop_reason demo (Claude Agent SDK)

Shows how `stop_reason` behaves in the **Claude Agent SDK** (`claude-agent-sdk`,
Python) using a `get_weather` tool-use example.

## Setup

```bash
pip install -r requirements.txt
```

Auth: the SDK drives the bundled `claude` CLI, so it reuses whatever
credentials are already configured — either an `ANTHROPIC_API_KEY` env var,
or an existing `claude` / `ant auth login` session. If you're already
logged in to Claude Code on this machine, no extra setup is needed.

## Run

```bash
python3 weather_example.py
```

This asks for the weather in Paris, Tokyo, and the (fictional) Atlantis,
which triggers three parallel `get_weather` tool calls — one of them hitting
the tool's error path — followed by a final text answer.

## What to look at

- `weather_example.py` — defines the `get_weather` tool and the
  `ClaudeAgentOptions` (custom system prompt, built-in tools disabled,
  `include_partial_messages=True`), then streams `query()`.
- `lib/sdk_parser.py` — formats/logs each message and stream event.

Key thing this demo surfaces: the per-turn `stop_reason` (`"tool_use"`
then `"end_turn"`) drives the loop inside the engine. It is available on each
`AssistantMessage.stop_reason`, and `include_partial_messages` is turned on to
also show the raw stream (`message_delta` events) it comes from. (Corrected
on 2026-11-04: an earlier version said `AssistantMessage.stop_reason` is not
populated per turn, which is wrong for the installed SDK 0.2.145.) Tool results are also appended to the conversation for you —
they arrive as an already-built `UserMessage(content=[ToolResultBlock(...)])`,
not something you construct yourself. `ResultMessage.stop_reason` carries the
final, session-level stop reason.

## Cost

Each run makes real API calls through your Claude account (roughly $0.01 for
the default prompt).

## Raw API version (`weather_example_raw_api.py`)

Same scenario, same tool, same prompt — but implemented with the raw
`anthropic` Python SDK instead of the Claude Agent SDK, with the
agentic loop written by hand instead of driven by `query()`. See
`CONCETTI.md` sections 7-10 for the concepts this highlights.

```bash
export ANTHROPIC_API_KEY=<your key>
python3 weather_example_raw_api.py
```

Key differences from the Agent SDK version:

- **Authentication**: requires `ANTHROPIC_API_KEY` in the environment.
  Unlike the Agent SDK (which reuses the already-authenticated `claude`
  CLI session), the raw `anthropic` package does not inherit that
  session — being logged in to Claude Code is not enough here.
- **Billing**: a separate direct call to the Messages API, billed on the
  same account. There is no automatically computed `total_cost_usd` like
  `ResultMessage` gives you — only token counts in `response.usage` per
  call.
- **What to look at in the logs**: `stop_reason` appears directly on
  every `response` and our own loop acts on it; the
  `tool_result` message is visibly built and appended by our own code
  (`>> manually appended user message`), instead of the harness doing it
  silently.

Uses `claude-haiku-4-5` (cheaper, appropriate for this simple repeated
demo) rather than the default recommended model for new Claude API code.
