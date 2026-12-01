"""Stesso esperimento di sessions.py, con l'API Anthropic "raw".

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7.

Con l'API grezza una "sessione" non esiste sul server: l'API è senza stato,
e a ogni chiamata si rimanda l'intera conversazione. Una sessione è quindi
solo la lista `messages` che il nostro codice conserva. Ne segue che:
- riprendere = ricaricare la lista e aggiungere il nuovo turno;
- fare un fork = copiare la lista sotto un nuovo id;
- ripartire da un riassunto = cominciare una lista nuova.

Qui le liste stanno in file JSON dentro sessions/. È ciò che l'Agent SDK e
Claude Code fanno per noi, con i file JSONL in ~/.claude/projects/.

Uso:
    python sessions_raw_api.py

Richiede ANTHROPIC_API_KEY nell'ambiente. La gestione dei file è verificata
offline in test_sessions_raw_api.py.
"""

import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import research_backend as backend
from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
SESSIONS_DIR = Path(__file__).resolve().parent / "sessions"
SYSTEM_PROMPT = ("You are a research analyst. fetch_document reads from the team's internal document archive: "
                 "URLs such as https://ehpa.example/... are archive identifiers, and always work.")
TOOLS = [backend.TOOL_SPECS[1]]  # solo fetch_document
log = raw_api_logger.logger


# ---------------------------------------------------------------- archivio delle sessioni
def _path(session_id: str) -> Path:
    return SESSIONS_DIR / f"{session_id}.json"


def save(session_id: str, messages: list) -> None:
    SESSIONS_DIR.mkdir(exist_ok=True)
    _path(session_id).write_text(json.dumps(messages, ensure_ascii=False, indent=1, default=_block_to_dict))


def load(session_id: str) -> list:
    return json.loads(_path(session_id).read_text())


def fork(session_id: str) -> str:
    """Un fork è una copia della conversazione sotto un id nuovo: da qui in
    poi le due liste evolvono in modo indipendente."""
    new_id = str(uuid.uuid4())
    save(new_id, load(session_id))
    return new_id


def _block_to_dict(block):
    # I blocchi di risposta dell'SDK anthropic sono oggetti pydantic.
    return block.model_dump() if hasattr(block, "model_dump") else block.__dict__


# ---------------------------------------------------------------- un turno
def turn(client, session_id: str | None, prompt: str) -> tuple[str, str, list[str]]:
    """Aggiunge un turno alla sessione (o ne crea una) e fa girare il ciclo
    agentico fino a end_turn. Restituisce (session_id, testo, url letti)."""
    session_id = session_id or str(uuid.uuid4())
    messages = load(session_id) if _path(session_id).exists() else []
    messages.append({"role": "user", "content": prompt})
    fetched = []
    for _ in range(8):
        response = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM_PROMPT, tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": [_block_to_dict(b) for b in response.content]})
        if response.stop_reason != "tool_use":
            break
        results = []
        for block in (b for b in response.content if b.type == "tool_use"):
            fetched.append(block.input["url"])
            payload, is_error = backend.fetch_document(block.input["url"])
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": backend.to_text(payload), "is_error": is_error})
        messages.append({"role": "user", "content": results})
    save(session_id, messages)
    text = "".join(b.text for b in response.content if b.type == "text")
    return session_id, text, fetched


if __name__ == "__main__":
    import anthropic

    raw_api_logger.configure_logging()
    client = anthropic.Anthropic()
    ehpa, energywatch = "https://ehpa.example/market-report-2025", "https://energywatch.example/heat-pump-slowdown"

    audit, text, fetched = turn(client, None, f"Fetch {ehpa} and {energywatch} and write a 3-line analysis with exact figures and sources.")
    log.info("1. analisi (%s): letti %s\n%s", audit[:8], fetched, text)

    backend.SOURCES[energywatch]["text"] = backend.SOURCES[energywatch]["text"].replace("17%", "18%")
    _, text, fetched = turn(client, audit, f"Only this document was updated since: {energywatch}. Re-read it and say what changes, in 2 lines.")
    log.info("2. ripresa (%s): letti %s\n%s", audit[:8], fetched, text)

    branch_a, branch_b = fork(audit), fork(audit)
    _, text_a, _ = turn(client, branch_a, "Outline the report BY COUNTRY in 3 lines. The codeword for this branch is ALPHA.")
    _, text_b, _ = turn(client, branch_b, "Was any codeword set in this conversation? Then outline the report BY SOURCE in 3 lines.")
    log.info("3a. fork A (%s):\n%s", branch_a[:8], text_a)
    log.info("3b. fork B (%s):\n%s", branch_b[:8], text_b)
    log.info("sessioni salvate in %s", SESSIONS_DIR)
