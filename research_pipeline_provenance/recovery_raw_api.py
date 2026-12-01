"""Crash recovery con manifest, con l'API Anthropic "raw".

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7bis.

Stesso esperimento di recovery.py. Qui le deleghe le esegue il nostro
codice, quindi la protezione contro il lavoro rifatto è strutturale: se il
coordinator chiede un sottotema già nel manifest, il ricercatore non parte e
il tool_result è il JSON salvato.

Uso:
    python recovery_raw_api.py

Richiede ANTHROPIC_API_KEY nell'ambiente. Verificato offline in
test_recovery_raw_api.py con un client finto.
"""

import asyncio
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import research_backend as backend
import state_store
from research_raw_api import DELEGATION_TOOLS, MAX_TURNS, MODEL_COORDINATOR, run_researcher, run_synthesizer, text_of
from shared import raw_api_logger

STATE_DIR = Path(__file__).resolve().parent / "state_raw"
log = raw_api_logger.logger


class SimulatedCrash(Exception):
    pass


async def research_or_reuse(client, subtopic: str, state_dir: Path, completed: dict, trace: dict) -> str:
    key = state_store.subtopic_key(subtopic)
    if key in completed:
        # CONCETTO 7bis (CONCETTI.md): il sottotema è nel manifest. Niente
        # nuova ricerca: il coordinator riceve il risultato salvato.
        trace["reused"].append(key)
        return json.dumps(completed[key], ensure_ascii=False)
    output = await run_researcher(client, subtopic)
    trace["launched"].append(key)
    result = state_store.parse_result(output)
    if key and result:
        # Ogni agente esporta il proprio stato appena finisce.
        state_store.save_agent_state(state_dir, key, result)
        trace["saved"].append(key)
    return output


async def run_recoverable(client, state_dir: Path = STATE_DIR, crash_after: int | None = None) -> dict:
    completed = state_store.load_completed(state_dir)
    trace = {"resumed_with": list(completed), "launched": [], "reused": [], "saved": [], "synthesis_input": "", "report": ""}
    system = backend.COORDINATOR_PROMPT + (state_store.resume_section(completed) if completed else "")
    messages = [{"role": "user", "content": f"Produce the report on: {backend.TOPIC}"}]
    for turn in range(1, MAX_TURNS + 1):
        response = await client.messages.create(model=MODEL_COORDINATOR, max_tokens=4096, system=system,
                                                tools=DELEGATION_TOOLS, messages=messages)
        if response.stop_reason != "tool_use":
            trace["report"] = trace["report"] or text_of(response)
            return trace
        messages.append({"role": "assistant", "content": response.content})
        blocks = [b for b in response.content if b.type == "tool_use"]
        results = {}
        research = [b for b in blocks if b.name == "delegate_research"]
        for block in research:
            # In sequenza qui, per poter simulare il crash dopo N ricercatori
            # esatti; research_raw_api.py mostra la versione in parallelo.
            results[block.id] = await research_or_reuse(client, block.input["subtopic"], state_dir, completed, trace)
            if crash_after is not None and len(trace["saved"]) >= crash_after:
                raise SimulatedCrash(trace)
        for block in (b for b in blocks if b.name == "delegate_synthesis"):
            trace["synthesis_input"] = block.input["findings"]
            trace["report"] = results[block.id] = await run_synthesizer(client, block.input["findings"], block.input.get("reconciliation", ""))
        messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": b.id, "content": results[b.id]} for b in blocks]})
    return trace


async def main(client, crash_after: int = 2) -> None:
    shutil.rmtree(STATE_DIR, ignore_errors=True)
    try:
        await run_recoverable(client, crash_after=crash_after)
    except SimulatedCrash as crash:
        log.info("*** CRASH SIMULATO: salvati %s", crash.args[0]["saved"])
    trace = await run_recoverable(client)
    log.info("ripartenza: dal manifest %s, riusati %s, nuovi %s", trace["resumed_with"], trace["reused"], trace["launched"])
    for check, ok in backend.check_report(trace["report"]).items():
        log.info("  %-40s %s", check, "OK" if ok else "NO")


if __name__ == "__main__":
    import anthropic

    raw_api_logger.configure_logging()
    asyncio.run(main(anthropic.AsyncAnthropic()))
