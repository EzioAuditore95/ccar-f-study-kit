"""Sistema di ricerca multi-agente con il Claude Agent SDK: coordinator,
ricercatori in parallelo, sintesi con provenienza delle fonti.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

È lo scenario 3 della guida d'esame ("Multi-Agent Research System") e il
Preparation Exercise 4. Il backend (fonti, tool, prompt, verifica del
report) sta in research_backend.py, condiviso con research_raw_api.py.

Uso:
    python research.py

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import (
    AgentDefinition,
    ClaudeAgentOptions,
    HookMatcher,
    PermissionResultAllow,
    PermissionResultDeny,
    ToolPermissionContext,
    create_sdk_mcp_server,
    query,
    tool,
)

import research_backend as backend
from shared.message_logger import configure_logging, log_message, logger

MODEL_COORDINATOR = "claude-sonnet-5-5"
MODEL = "claude-haiku-4-5"
SERVER = "research"
QUALIFIED = [f"mcp__{SERVER}__{spec['name']}" for spec in backend.TOOL_SPECS]


# ---------------------------------------------------------------- tool
def _make_tool(spec: dict):
    @tool(spec["name"], spec["description"], spec["input_schema"])
    async def _run(args: dict) -> dict:
        payload, is_error = backend.execute(spec["name"], args)
        return {"content": [{"type": "text", "text": backend.to_text(payload)}], "is_error": is_error}

    return _run


RESEARCH_SERVER = create_sdk_mcp_server(name=SERVER, tools=[_make_tool(s) for s in backend.TOOL_SPECS])

# ---------------------------------------------------------------- subagenti
# CONCETTO 1 (CONCETTI.md): due ruoli, due AgentDefinition. Il ricercatore
# ha i tool di ricerca; il sintetizzatore nessuno: lavora SOLO su ciò che
# riceve nel prompt di delega.
AGENTS = {
    "researcher": AgentDefinition(
        description="Researches ONE subtopic and returns structured findings with sources and dates.",
        prompt=backend.RESEARCHER_PROMPT,
        tools=QUALIFIED,
        model=MODEL,
    ),
    "synthesizer": AgentDefinition(
        description="Writes the final report from the researchers' structured findings, passed in its prompt.",
        prompt=backend.SYNTHESIZER_PROMPT,
        tools=[],
        model=MODEL,
    ),
}


# ---------------------------------------------------------------- controlli
async def can_use_tool(tool_name: str, tool_input: dict, context: ToolPermissionContext):
    # Lezione di coordinator_agent_basic/: i tool MCP registrati sulla
    # sessione sono visibili anche al coordinator. Solo i subagenti
    # (agent_id valorizzato) possono cercare.
    if tool_name in QUALIFIED and context.agent_id is None:
        return PermissionResultDeny(message="The coordinator must delegate research to a researcher subagent.")
    return PermissionResultAllow()


TRIMMED: list[tuple[int, int]] = []


async def trim_search_output(hook_input, tool_use_id, context):
    # CONCETTO 5 (CONCETTI.md): i risultati di ricerca arrivano con 16 campi
    # ciascuno; al ricercatore ne servono 4. Il taglio avviene PRIMA che
    # entrino nel suo contesto.
    blocks = hook_input["tool_response"]
    payload = json.loads(blocks[0]["text"])
    trimmed = backend.trim_search_results(payload)
    TRIMMED.append((len(blocks[0]["text"]), len(backend.to_text(trimmed))))
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                   "updatedMCPToolOutput": [{"type": "text", "text": backend.to_text(trimmed)}]}}


OPTIONS = ClaudeAgentOptions(
    system_prompt=backend.COORDINATOR_PROMPT,
    model=MODEL_COORDINATOR,
    # Il tool built-in di delega va abilitato esplicitamente: con tools=[]
    # (tutti i built-in spenti) il coordinator non vede "Agent" e non può
    # delegare. Verificato dal vivo: risponde chiedendo come procedere.
    tools=["Agent"],
    mcp_servers={SERVER: RESEARCH_SERVER},
    agents=AGENTS,
    allowed_tools=["Agent"],
    can_use_tool=can_use_tool,
    hooks={"PostToolUse": [HookMatcher(matcher=f"mcp__{SERVER}__web_search", hooks=[trim_search_output])]},
    max_turns=20,
)


# ---------------------------------------------------------------- esecuzione
async def run() -> None:
    start = time.monotonic()
    t = lambda: time.monotonic() - start  # noqa: E731
    delegations: dict[str, dict] = {}   # tool_use_id dell'Agent -> info sulla delega
    first_batch_size = None
    report, cost = "", 0.0

    async for message in query(prompt=f"Produce the report on: {backend.TOPIC}", options=OPTIONS):
        log_message(message)
        name = type(message).__name__
        parent = getattr(message, "parent_tool_use_id", None)
        if name == "AssistantMessage" and parent is None:
            agent_calls = [b for b in message.content if type(b).__name__ == "ToolUseBlock" and b.name == "Agent"]
            # CONCETTO 2 (CONCETTI.md): quante deleghe nella STESSA risposta.
            if agent_calls and first_batch_size is None:
                first_batch_size = len(agent_calls)
            for block in agent_calls:
                delegations[block.id] = {"type": block.input.get("subagent_type"), "prompt": block.input.get("prompt", ""),
                                         "launched": t(), "first_activity": None, "last_activity": None, "final_text": ""}
        elif name == "AssistantMessage" and parent in delegations:
            info = delegations[parent]
            info["first_activity"] = info["first_activity"] or t()
            info["last_activity"] = t()
            texts = [b.text for b in message.content if type(b).__name__ == "TextBlock"]
            if texts:
                info["final_text"] = texts[-1]
        elif name == "ResultMessage":
            # Arriva un ResultMessage anche a ogni ripresa del coordinator
            # dopo la notifica di un subagente: vale l'ultimo.
            report, cost = message.result or "", message.total_cost_usd or 0.0

    logger.info("costo totale: $%.4f, durata: %.0fs", cost, t())
    summarize(delegations, first_batch_size, report)


def summarize(delegations: dict, first_batch_size: int | None, report: str) -> None:
    logger.info("\n=== Deleghe (CONCETTI 1-2)")
    logger.info("deleghe nella prima risposta del coordinator: %s", first_batch_size)
    for tool_id, info in delegations.items():
        window = f"{info['first_activity']:.0f}s-{info['last_activity']:.0f}s" if info["first_activity"] else "nessuna attività vista"
        logger.info("%-11s lanciato a %.0fs, attivo %s, prompt: %s", info["type"], info["launched"], window,
                    info["prompt"][:90].replace("\n", " "))

    researchers = [i for i in delegations.values() if i["type"] == "researcher"]
    logger.info("\n=== Output strutturato dei ricercatori (CONCETTI 3-4)")
    for info in researchers:
        try:
            data = json.loads(info["final_text"][info["final_text"].index("{"):info["final_text"].rindex("}") + 1])
            logger.info("%s: status=%s, findings=%d, error=%s", data.get("subtopic"), data.get("status"),
                        len(data.get("findings", [])), json.dumps(data.get("error")))
        except ValueError:
            logger.info("output non JSON: %s", info["final_text"][:200])

    synth = [i for i in delegations.values() if i["type"] == "synthesizer"]
    if synth:
        # CONCETTO 1 (CONCETTI.md): il sintetizzatore vede SOLO il suo prompt.
        # Controlliamo che il coordinator ci abbia messo i dati, compresi i
        # fallimenti.
        prompt = synth[0]["prompt"]
        logger.info("\n=== Contesto passato al sintetizzatore: %d caratteri", len(prompt))
        for needle in ("21%", "17%", "13%", "timeout", "partial"):
            logger.info("  contiene %-8s %s", repr(needle), needle.lower() in prompt.lower())
        # CONCETTO 6bis (CONCETTI.md): il coordinator ha deciso come trattare
        # i conflitti PRIMA della sintesi?
        if "RECONCILIATION:" in prompt:
            block = prompt[prompt.index("RECONCILIATION:"):].split("\n\n")[0]
            logger.info("  decisioni del coordinator sui conflitti:\n%s", block)
        else:
            logger.info("  nessun blocco RECONCILIATION nel prompt del sintetizzatore")

    if TRIMMED:
        before, after = sum(b for b, _ in TRIMMED), sum(a for _, a in TRIMMED)
        logger.info("\n=== Riduzione dell'output di ricerca (CONCETTO 5): %d chiamate, %d -> %d caratteri (-%.0f%%)",
                    len(TRIMMED), before, after, 100 * (1 - after / before))

    logger.info("\n=== Report finale\n%s", report)
    logger.info("\n=== Verifica del report (CONCETTO 6)")
    for check, ok in backend.check_report(report).items():
        logger.info("  %-40s %s", check, "OK" if ok else "NO")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
