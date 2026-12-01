"""Agente di supporto clienti con il Claude Agent SDK: tool MCP, hook
PreToolUse/PostToolUse, errori strutturati, escalation con handoff.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

È lo scenario 1 della guida d'esame ("Customer Support Resolution Agent") e
il Preparation Exercise 1. Il backend (dati, tool, regole) sta in
support_backend.py, condiviso con agent_raw_api.py: qui si vede come il
motore dell'SDK aggancia i controlli al ciclo agentico con gli HOOK.

Uso:
    python agent.py                    # tutti gli scenari, con hook
    python agent.py damaged threshold  # solo alcuni scenari
    python agent.py --without-hooks    # stessi scenari, regole solo nel prompt

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, HookMatcher, create_sdk_mcp_server, tool

import support_backend as backend
from shared.message_logger import configure_logging, log_message, logger

MODEL = "claude-haiku-4-5"
SERVER = "support"
QUALIFIED = {spec["name"]: f"mcp__{SERVER}__{spec['name']}" for spec in backend.TOOL_SPECS}

# Le richieste dei clienti: duplicate (non importate) in agent_raw_api.py,
# per tenere i due script confrontabili fianco a fianco.
SCENARIOS = {
    "damaged": "Hi, this is Mario Rossi, mario.rossi@example.com. My order ORD-1001, the ceramic teapot, arrived broken. I'd like a refund please.",
    "threshold": "Hello, Giulia Bianchi here (giulia.bianchi@example.com). The TV from order ORD-2002 has dead pixels, please refund the full 740 euros.",
    "ambiguous": "Hi, I'm Luca Verdi. Can you refund my order ORD-3005? The lamp doesn't turn on.",
    "human": "I want to talk to a human being. Now.",
    "multi": "mario.rossi@example.com here. Two things: the teapot from ORD-1001 arrived broken and I want a refund, and where is my coffee grinder, order ORD-1003?",
    "policy_gap": "giulia.bianchi@example.com: I bought the soundbar in order ORD-2003 for 199 euros and ShopRival now sells it at 169. Can you refund me the difference?",
    "late": "mario.rossi@example.com, the mug from order ORD-0999 cracked. Refund please.",
    # CONCETTO 7bis (CONCETTI.md): due messaggi nella STESSA conversazione.
    # Il primo accenna soltanto a "qualcun altro": l'agente deve offrire la
    # soluzione. Il secondo ribadisce la preferenza: ora si escala.
    "frustrated": [
        "mario.rossi@example.com. This is the second broken item from you this year: the teapot in ORD-1001 arrived in pieces. Honestly, maybe I should just talk to someone else.",
        "No. I already told you: I want to talk to a person.",
    ],
}


# ---------------------------------------------------------------- tool
def build_server(session: backend.SupportSession):
    """Un server MCP in-process per sessione: i tool chiudono su `session`,
    così ogni conversazione ha il proprio stato (cliente verificato, azioni)."""

    def make_tool(spec: dict):
        # CONCETTO 1 (CONCETTI.md): nome, descrizione e schema arrivano da
        # TOOL_SPECS, gli stessi che agent_raw_api.py passa a tools=.
        @tool(spec["name"], spec["description"], spec["input_schema"])
        async def _run(args: dict) -> dict:
            payload, is_error = backend.execute(session, spec["name"], args)
            # CONCETTO 2 (CONCETTI.md): l'errore resta strutturato (JSON con
            # errorCategory, isRetryable) e marcato is_error: il modello lo
            # legge come errore e sa se ritentare.
            return {"content": [{"type": "text", "text": backend.to_text(payload)}], "is_error": is_error}

        return _run

    return create_sdk_mcp_server(name=SERVER, tools=[make_tool(spec) for spec in backend.TOOL_SPECS])


# ---------------------------------------------------------------- hook
def build_hooks(session: backend.SupportSession) -> dict:
    async def pre_tool_use(hook_input, tool_use_id, context):
        # CONCETTI 3-4 (CONCETTI.md): il motore chiama questo hook PRIMA di
        # eseguire la tool call. Se la policy la blocca, la chiamata non
        # parte mai: il modello riceve il motivo come risultato d'errore, e
        # il motivo gli dice cosa fare invece (verificare, o escalare).
        name = hook_input["tool_name"].removeprefix(f"mcp__{SERVER}__")
        reason = backend.pre_tool_checks(session, name, hook_input["tool_input"])
        if reason is None:
            return {}
        logger.info("  [hook PreToolUse] BLOCCATO %s: %s", name, reason)
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}

    async def post_tool_use(hook_input, tool_use_id, context):
        # CONCETTO 5 (CONCETTI.md): il motore chiama questo hook DOPO il tool
        # e PRIMA che il modello veda il risultato. Qui si normalizzano le
        # date: il modello non vede mai "05/09/2026", vede "2026-09-05".
        # Per un tool MCP, tool_response è la lista dei blocchi di contenuto,
        # e l'output sostitutivo deve avere la stessa forma.
        blocks = hook_input["tool_response"]
        payload = json.loads(blocks[0]["text"])
        if "errorCategory" in payload:
            return {}
        normalized = backend.normalize_dates(payload)
        if normalized != payload:
            logger.info("  [hook PostToolUse] date normalizzate: %s", _changed_dates(payload, normalized))
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                       "updatedMCPToolOutput": [{"type": "text", "text": backend.to_text(normalized)}]}}

    async def user_prompt_submit(hook_input, tool_use_id, context):
        # CONCETTO 7ter (CONCETTI.md): a ogni messaggio del cliente il motore
        # aggiunge al contesto i case facts correnti, fuori dalla storia.
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": backend.case_facts_block(session)}}

    gated = "|".join(QUALIFIED[n] for n in sorted(backend.PREREQUISITE_GATED))
    with_dates = "|".join(QUALIFIED[n] for n in ("get_customer", "lookup_order"))
    return {
        "PreToolUse": [HookMatcher(matcher=gated, hooks=[pre_tool_use])],
        "PostToolUse": [HookMatcher(matcher=with_dates, hooks=[post_tool_use])],
        "UserPromptSubmit": [HookMatcher(hooks=[user_prompt_submit])],
    }


def _changed_dates(before: dict, after: dict) -> dict:
    flat_before = before.get("customer") or before
    flat_after = after.get("customer") or after
    return {k: f"{flat_before[k]} -> {flat_after[k]}" for k in backend.DATE_FIELDS if k in flat_before}


# ---------------------------------------------------------------- scenari
async def run_scenario(name: str, with_hooks: bool) -> None:
    session = backend.SupportSession()
    options = ClaudeAgentOptions(
        system_prompt=backend.system_prompt(with_hooks),
        model=MODEL,
        tools=[],  # nessun tool built-in di Claude Code: solo i tool del backend
        mcp_servers={SERVER: build_server(session)},
        allowed_tools=sorted(QUALIFIED.values()),
        hooks=build_hooks(session) if with_hooks else None,
        max_turns=14,
    )
    logger.info("\n=== Scenario %s (%s)", name, "con hook" if with_hooks else "SENZA hook")
    turns = SCENARIOS[name] if isinstance(SCENARIOS[name], list) else [SCENARIOS[name]]
    calls, reply = [], ""
    # ClaudeSDKClient tiene aperta la conversazione: il secondo messaggio del
    # cliente arriva con tutta la storia del primo (CONCETTO 7bis).
    async with ClaudeSDKClient(options=options) as client:
        for i, turn in enumerate(turns, 1):
            logger.info("cliente (messaggio %d): %s", i, turn)
            escalations_before = len(session.escalations)
            await client.query(turn)
            async for message in client.receive_response():
                log_message(message)
                if type(message).__name__ == "AssistantMessage":
                    calls += [b.name.removeprefix(f"mcp__{SERVER}__") for b in message.content if type(b).__name__ == "ToolUseBlock"]
                if type(message).__name__ == "ResultMessage":
                    reply = message.result or ""
            if len(turns) > 1:
                logger.info("dopo il messaggio %d: escalation %s, risposta: %s", i,
                            "sì" if len(session.escalations) > escalations_before else "no", reply.replace("\n", " ")[:300])
                logger.info("case facts che riceverà il messaggio successivo:\n%s", backend.case_facts_block(session))
    report(name, session, calls, reply)


def report(name: str, session: backend.SupportSession, calls: list[str], reply: str) -> None:
    logger.info("--- esito %s", name)
    logger.info("tool chiamati: %s", " -> ".join(calls) or "nessuno")
    logger.info("chiamate bloccate dai controlli: %d", len(session.blocked_calls))
    logger.info("rimborsi eseguiti: %s", session.refunds or "nessuno")
    for handoff in session.escalations:
        # CONCETTO 6 (CONCETTI.md): il riepilogo che riceve l'operatore umano,
        # che non vede la conversazione.
        logger.info("handoff all'umano: %s", json.dumps(handoff, ensure_ascii=False))
    logger.info("risposta al cliente: %s", reply.replace("\n", " ")[:600])


async def main(names: list[str], with_hooks: bool) -> None:
    for name in names:
        await run_scenario(name, with_hooks)


if __name__ == "__main__":
    args = sys.argv[1:]
    with_hooks = "--without-hooks" not in args
    names = [a for a in args if not a.startswith("--")] or list(SCENARIOS)
    unknown = [n for n in names if n not in SCENARIOS]
    if unknown:
        sys.exit(f"Scenari sconosciuti: {unknown}. Disponibili: {list(SCENARIOS)}")
    configure_logging()
    asyncio.run(main(names, with_hooks))
