"""Stesso sistema di ricerca di research.py, con l'API Anthropic "raw"
(pacchetto `anthropic`) e l'orchestrazione scritta a mano.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 8 per il
confronto diretto con research.py.

Qui non ci sono AgentDefinition né tool Agent: un "subagente" è una
chiamata (o un ciclo di chiamate) indipendente, con il proprio system
prompt, i propri tool e i propri messages. Il coordinator delega con due
tool che il NOSTRO codice esegue:
- delegate_research(subtopic): lancia un ciclo "ricercatore". Se il
  coordinator ne chiede più d'uno nella stessa risposta, girano in
  parallelo (asyncio.gather sul client asincrono);
- delegate_synthesis(findings): lancia il sintetizzatore. I dati da
  sintetizzare sono l'INPUT del tool, quindi il passaggio esplicito del
  contesto è garantito dalla struttura, non chiesto nel prompt.

Uso:
    python research_raw_api.py

Richiede ANTHROPIC_API_KEY nell'ambiente. Il ciclo è verificato offline in
test_research_raw_api.py con un client finto.
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import research_backend as backend
from shared import raw_api_logger

MODEL_COORDINATOR = "claude-sonnet-5-5"
MODEL = "claude-haiku-4-5"
MAX_TURNS = 10
log = raw_api_logger.logger

DELEGATION_TOOLS = [
    {
        "name": "delegate_research",
        "description": "Start a researcher subagent on ONE subtopic. Call it several times in the same response to research subtopics in parallel.",
        "input_schema": {"type": "object", "properties": {"subtopic": {"type": "string"}}, "required": ["subtopic"]},
    },
    {
        "name": "delegate_synthesis",
        "description": ("Start the synthesizer subagent. It sees ONLY what you pass here: include the complete JSON "
                        "returned by every researcher, failures and partial results included."),
        "input_schema": {"type": "object", "properties": {
            "reconciliation": {"type": "string", "description": "Your RECONCILIATION block: one line per conflict reported by the researchers."},
            "findings": {"type": "string", "description": "All researchers' JSON outputs."}},
                         "required": ["reconciliation", "findings"]},
    },
]


def text_of(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")


async def run_researcher(client, subtopic: str) -> str:
    """Un subagente ricercatore: il suo ciclo agentico, i suoi messages."""
    messages = [{"role": "user", "content": f"Subtopic: {subtopic}. Overall topic: {backend.TOPIC}."}]
    for _ in range(MAX_TURNS):
        response = await client.messages.create(model=MODEL, max_tokens=2048, system=backend.RESEARCHER_PROMPT,
                                                tools=backend.TOOL_SPECS, messages=messages)
        if response.stop_reason != "tool_use":
            return text_of(response)
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in (b for b in response.content if b.type == "tool_use"):
            payload, is_error = backend.execute(block.name, block.input)
            if block.name == "web_search":
                # CONCETTO 5 (CONCETTI.md): stesso taglio dell'hook PostToolUse
                # di research.py, fatto a mano prima di entrare in messages.
                payload = backend.trim_search_results(payload)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": backend.to_text(payload), "is_error": is_error})
        messages.append({"role": "user", "content": results})
    # CONCETTO 4 (CONCETTI.md): anche il backstop produce un errore
    # strutturato, non un silenzio.
    return json.dumps({"subtopic": subtopic, "status": "failed", "findings": [],
                       "error": {"failure_type": "max_turns", "attempted_queries": [], "partial_results_count": 0, "alternatives": []}})


async def run_synthesizer(client, findings: str, reconciliation: str = "") -> str:
    """Il sintetizzatore: una sola chiamata, nessun tool. Vede solo ciò che
    gli passa il coordinator: le decisioni sui conflitti e i findings."""
    content = f"{reconciliation}\n\nFindings from the researchers:\n{findings}"
    response = await client.messages.create(model=MODEL, max_tokens=4096, system=backend.SYNTHESIZER_PROMPT,
                                            messages=[{"role": "user", "content": content}])
    return text_of(response)


async def run(client) -> tuple[str, dict]:
    trace = {"parallel_batches": [], "synthesis_input": ""}
    messages = [{"role": "user", "content": f"Produce the report on: {backend.TOPIC}"}]
    for turn in range(1, MAX_TURNS + 1):
        response = await client.messages.create(model=MODEL_COORDINATOR, max_tokens=4096, system=backend.COORDINATOR_PROMPT,
                                                tools=DELEGATION_TOOLS, messages=messages)
        raw_api_logger.log_response(response, turn)
        if response.stop_reason != "tool_use":
            return text_of(response), trace
        messages.append({"role": "assistant", "content": response.content})
        blocks = [b for b in response.content if b.type == "tool_use"]

        research = [b for b in blocks if b.name == "delegate_research"]
        results = {}
        if research:
            # CONCETTO 2 (CONCETTI.md): tutte le deleghe della stessa risposta
            # partono insieme.
            trace["parallel_batches"].append(len(research))
            outputs = await asyncio.gather(*(run_researcher(client, b.input["subtopic"]) for b in research))
            results.update({b.id: out for b, out in zip(research, outputs)})
        for block in (b for b in blocks if b.name == "delegate_synthesis"):
            # CONCETTO 6bis (CONCETTI.md): le decisioni sui conflitti sono un
            # campo obbligatorio della delega, come i findings.
            trace["synthesis_input"] = block.input["findings"]
            trace["reconciliation"] = block.input.get("reconciliation", "")
            report = await run_synthesizer(client, block.input["findings"], trace["reconciliation"])
            results[block.id] = report
            trace["report"] = report
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": results[b.id]} for b in blocks
        ]})
    return trace.get("report", ""), trace


if __name__ == "__main__":
    import anthropic

    raw_api_logger.configure_logging()
    final, trace = asyncio.run(run(anthropic.AsyncAnthropic()))
    log.info("\nricercatori lanciati per risposta del coordinator: %s", trace["parallel_batches"])
    log.info("contesto passato al sintetizzatore: %d caratteri", len(trace["synthesis_input"]))
    log.info("\n=== Report finale\n%s", trace.get("report") or final)
    for check, ok in backend.check_report(trace.get("report") or final).items():
        log.info("  %-40s %s", check, "OK" if ok else "NO")
