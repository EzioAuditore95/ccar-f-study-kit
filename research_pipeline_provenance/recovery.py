"""Crash recovery con manifest, con il Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7bis.

Lo stesso sistema di research.py, in due esecuzioni:
1. la prima si interrompe di proposito dopo che N ricercatori hanno finito,
   come un processo che cade a metà lavoro. Ogni ricercatore completato ha
   già esportato il suo risultato, e il manifest lo elenca;
2. la seconda carica il manifest, aggiunge al prompt del coordinator i
   risultati salvati e gli chiede di delegare solo i sottotemi mancanti. Un
   hook PreToolUse sul tool Agent nega comunque una delega già completata.

Uso:
    python recovery.py                 # crash dopo 2 ricercatori, poi ripresa
    python recovery.py --crash-after 1

Richiede che la CLI di Claude Code sia autenticata.
"""

import asyncio
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher, query

import research_backend as backend
import state_store
from research import AGENTS, MODEL_COORDINATOR, RESEARCH_SERVER, SERVER, can_use_tool, trim_search_output
from shared.message_logger import configure_logging, log_message, logger

STATE_DIR = Path(__file__).resolve().parent / "state"


class SimulatedCrash(Exception):
    """Il processo "cade": nessun codice di pulizia, lo stato resta su disco."""


def build_hooks(completed: dict[str, dict], blocked: list[str]) -> dict:
    async def skip_completed(hook_input, tool_use_id, context):
        # CONCETTO 7bis (CONCETTI.md): il prompt chiede di non rifare il lavoro
        # già salvato; l'hook lo garantisce. Una delega a un ricercatore su un
        # sottotema già nel manifest non parte.
        tool_input = hook_input["tool_input"]
        key = state_store.subtopic_key(tool_input.get("prompt", ""))
        if tool_input.get("subagent_type") == "researcher" and key in completed:
            blocked.append(key)
            logger.info("  [hook PreToolUse] delega già nel manifest, negata: %s", key)
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": f"'{key}' is already in the manifest: use the saved JSON in your instructions."}}
        return {}

    return {
        "PreToolUse": [HookMatcher(matcher="Agent", hooks=[skip_completed])],
        "PostToolUse": [HookMatcher(matcher=f"mcp__{SERVER}__web_search", hooks=[trim_search_output])],
    }


def options(completed: dict[str, dict], blocked: list[str]) -> ClaudeAgentOptions:
    prompt = backend.COORDINATOR_PROMPT + (state_store.resume_section(completed) if completed else "")
    return ClaudeAgentOptions(
        system_prompt=prompt, model=MODEL_COORDINATOR, tools=["Agent"], mcp_servers={SERVER: RESEARCH_SERVER},
        agents=AGENTS, allowed_tools=["Agent"], can_use_tool=can_use_tool, hooks=build_hooks(completed, blocked), max_turns=20,
    )


async def run_once(crash_after: int | None) -> dict:
    """Un'esecuzione del sistema. Restituisce cosa è successo, per il confronto."""
    completed = state_store.load_completed(STATE_DIR)
    blocked: list[str] = []
    out = {"resumed_with": list(completed), "launched": [], "saved": [], "blocked": blocked, "synth_prompt": "", "report": "", "cost": 0.0}
    delegations: dict[str, dict] = {}
    start = time.monotonic()
    try:
        async for message in query(prompt=f"Produce the report on: {backend.TOPIC}", options=options(completed, blocked)):
            log_message(message)
            name, parent = type(message).__name__, getattr(message, "parent_tool_use_id", None)
            if name == "AssistantMessage" and parent is None:
                for block in (b for b in message.content if type(b).__name__ == "ToolUseBlock" and b.name == "Agent"):
                    delegations[block.id] = block.input
                    if block.input.get("subagent_type") == "researcher":
                        out["launched"].append(state_store.subtopic_key(block.input.get("prompt", "")))
                    else:
                        out["synth_prompt"] = block.input.get("prompt", "")
            elif name == "AssistantMessage" and parent in delegations and delegations[parent].get("subagent_type") == "researcher":
                text = "".join(b.text for b in message.content if type(b).__name__ == "TextBlock")
                result = state_store.parse_result(text)
                key = result and (state_store.subtopic_key(result["subtopic"]) or state_store.subtopic_key(delegations[parent].get("prompt", "")))
                if key and key not in out["saved"]:
                    # CONCETTO 7bis (CONCETTI.md): ogni agente esporta il proprio
                    # stato appena finisce, non alla fine dell'intero lavoro.
                    state_store.save_agent_state(STATE_DIR, key, result)
                    out["saved"].append(key)
                    logger.info("  [stato] salvato %s (%.0fs)", key, time.monotonic() - start)
                    if crash_after is not None and len(out["saved"]) >= crash_after:
                        raise SimulatedCrash
            elif name == "ResultMessage":
                out["report"], out["cost"] = message.result or "", message.total_cost_usd or 0.0
    except SimulatedCrash:
        logger.info("\n*** CRASH SIMULATO dopo %d ricercatori completati ***", len(out["saved"]))
    return out


async def main(crash_after: int) -> None:
    shutil.rmtree(STATE_DIR, ignore_errors=True)
    logger.info("=== 1. Prima esecuzione, interrotta dopo %d ricercatori", crash_after)
    first = await run_once(crash_after)
    logger.info("manifest dopo il crash: %s", state_store.load_manifest(STATE_DIR))

    logger.info("\n=== 2. Ripartenza dal manifest")
    second = await run_once(None)

    logger.info("\n=== Confronto (CONCETTO 7bis)")
    logger.info("prima esecuzione: ricercatori lanciati %s, salvati %s", first["launched"], first["saved"])
    logger.info("ripartenza: già nel manifest %s", second["resumed_with"])
    logger.info("ripartenza: ricercatori lanciati %s", second["launched"])
    logger.info("ripartenza: deleghe negate dall'hook %s", second["blocked"] or "nessuna")
    saved_values = [f["evidence_excerpt"][:40] for key in second["resumed_with"]
                    for f in state_store.load_completed(STATE_DIR)[key].get("findings", [])[:1]]
    logger.info("i risultati salvati arrivano al sintetizzatore? %s",
                {v: v.lower() in second["synth_prompt"].lower() for v in saved_values})
    logger.info("costo della ripartenza: $%.4f", second["cost"])
    logger.info("\n=== Verifica del report")
    for check, ok in backend.check_report(second["report"]).items():
        logger.info("  %-40s %s", check, "OK" if ok else "NO")


if __name__ == "__main__":
    args = sys.argv[1:]
    crash_after = int(args[args.index("--crash-after") + 1]) if "--crash-after" in args else 2
    configure_logging()
    asyncio.run(main(crash_after))
