"""Stesso agente di supporto di agent.py, ma con l'API Anthropic "raw"
(pacchetto `anthropic`) e il ciclo agentico scritto a mano.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 9 per il
confronto diretto con agent.py. I commenti qui sotto sono numerati come
quelli di agent.py.

Qui gli hook non esistono: non c'è un motore che chiama il nostro codice
prima e dopo ogni tool. Gli stessi controlli (support_backend.py) vanno
chiamati esplicitamente nel ciclo, nel punto in cui il nostro codice sta per
eseguire una tool call e subito dopo. La garanzia è la stessa; cambia chi
la aggancia.

Uso:
    python agent_raw_api.py                    # tutti gli scenari
    python agent_raw_api.py damaged threshold  # solo alcuni
    python agent_raw_api.py --without-hooks    # controlli spenti, regole solo nel prompt

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK, il pacchetto `anthropic` grezzo non eredita la sessione della CLI.
Il ciclo è verificato offline in test_agent_raw_api.py con un client finto.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import support_backend as backend
from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
MAX_TURNS = 14  # backstop: la condizione di uscita vera è stop_reason

# Duplicate (non importate) da agent.py: stessa convenzione dei dati di
# dominio vista negli altri script gemelli del repository.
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


def run_tool_call(session: backend.SupportSession, block, with_hooks: bool) -> dict:
    """Esegue UNA tool call richiesta dal modello e costruisce il tool_result.

    È il punto in cui, nell'SDK, il motore chiamerebbe gli hook: qui lo
    facciamo noi, prima e dopo l'esecuzione.
    """
    if with_hooks:
        # CONCETTI 3-4 (CONCETTI.md): equivalente di PreToolUse. Se la policy
        # blocca la chiamata, il tool NON viene eseguito: il modello riceve
        # il motivo come tool_result d'errore.
        reason = backend.pre_tool_checks(session, block.name, block.input)
        if reason is not None:
            raw_api_logger.logger.info("  [controllo pre-tool] BLOCCATO %s: %s", block.name, reason)
            return {"type": "tool_result", "tool_use_id": block.id, "content": reason, "is_error": True}

    payload, is_error = backend.execute(session, block.name, block.input)

    if with_hooks and not is_error:
        # CONCETTO 5 (CONCETTI.md): equivalente di PostToolUse. Le date
        # vengono normalizzate PRIMA di finire in `messages`, quindi il
        # modello non vede mai il formato originale.
        payload = backend.normalize_dates(payload)

    # CONCETTO 2 (CONCETTI.md): is_error va impostato a mano sul tool_result,
    # e il contenuto resta il JSON strutturato dell'errore.
    return {"type": "tool_result", "tool_use_id": block.id, "content": backend.to_text(payload), "is_error": is_error}


def run_scenario(client, name: str, with_hooks: bool = True) -> tuple[backend.SupportSession, list[str], str]:
    session = backend.SupportSession()
    turns = SCENARIOS[name] if isinstance(SCENARIOS[name], list) else [SCENARIOS[name]]
    messages = []
    calls, reply = [], ""
    raw_api_logger.logger.info("\n=== Scenario %s (%s)", name, "con controlli" if with_hooks else "SENZA controlli")

    for customer_message in turns:
        # CONCETTO 7bis (CONCETTI.md): ogni nuovo messaggio del cliente si
        # aggiunge alla storia COMPLETA, risposta precedente dell'agente
        # inclusa. L'API è senza stato: se la storia non viene rimandata, il
        # modello non sa che il cliente sta ribadendo una richiesta.
        messages.append({"role": "user", "content": customer_message})
        reply = run_agent_turn(client, session, messages, calls, with_hooks)
        messages.append({"role": "assistant", "content": reply or "(no text)"})

    report(name, session, calls, reply)
    return session, calls, reply


def run_agent_turn(client, session: backend.SupportSession, messages: list, calls: list[str], with_hooks: bool) -> str:
    """Il ciclo agentico per UN messaggio del cliente: gira finché il modello
    non risponde senza chiedere tool."""
    reply = ""
    for turn in range(1, MAX_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            # CONCETTO 7ter (CONCETTI.md): i case facts sono ricostruiti dal
            # codice a OGNI chiamata e stanno nel system prompt, fuori dalla
            # storia dei messaggi.
            system=backend.system_prompt(with_hooks) + "\n\n" + backend.case_facts_block(session),
            # CONCETTO 1 (CONCETTI.md): gli stessi TOOL_SPECS di agent.py, già
            # nel formato che l'API grezza si aspetta (name, description,
            # input_schema).
            tools=backend.TOOL_SPECS,
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)

        if response.stop_reason != "tool_use":
            reply = "".join(b.text for b in response.content if b.type == "text")
            break

        # Il turno assistant con i blocchi tool_use va rimandato così com'è,
        # prima dei tool_result che lo seguono.
        messages.append({"role": "assistant", "content": response.content})
        tool_uses = [b for b in response.content if b.type == "tool_use"]
        calls += [b.name for b in tool_uses]
        results = [run_tool_call(session, b, with_hooks) for b in tool_uses]
        messages.append({"role": "user", "content": results})
        raw_api_logger.log_tool_results(results)
    else:
        raw_api_logger.logger.warning("MAX_TURNS raggiunto senza stop_reason=end_turn")
    return reply


def report(name: str, session: backend.SupportSession, calls: list[str], reply: str) -> None:
    log = raw_api_logger.logger
    log.info("--- esito %s", name)
    log.info("tool chiamati: %s", " -> ".join(calls) or "nessuno")
    log.info("chiamate bloccate dai controlli: %d", len(session.blocked_calls))
    log.info("rimborsi eseguiti: %s", session.refunds or "nessuno")
    for handoff in session.escalations:
        log.info("handoff all'umano: %s", json.dumps(handoff, ensure_ascii=False))
    log.info("risposta al cliente: %s", reply.replace("\n", " ")[:600])


if __name__ == "__main__":
    import anthropic

    args = sys.argv[1:]
    with_hooks = "--without-hooks" not in args
    names = [a for a in args if not a.startswith("--")] or list(SCENARIOS)
    unknown = [n for n in names if n not in SCENARIOS]
    if unknown:
        sys.exit(f"Scenari sconosciuti: {unknown}. Disponibili: {list(SCENARIOS)}")
    raw_api_logger.configure_logging()
    client = anthropic.Anthropic()
    for scenario in names:
        run_scenario(client, scenario, with_hooks)
