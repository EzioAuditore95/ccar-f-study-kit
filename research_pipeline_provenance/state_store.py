"""Stato persistente dei subagenti e manifest per il crash recovery.

Guida ai concetti: vedi CONCETTI.md, sezione 7bis.

Ogni ricercatore che finisce esporta il proprio risultato in un file noto
(`<cartella>/<sottotema>.json`), e il manifest (`manifest.json`) elenca
quali sottotemi sono completi. Se il processo cade, alla ripartenza il
coordinator carica il manifest, riceve nel prompt i risultati salvati e
delega solo ciò che manca.

Condiviso e importato da recovery.py e recovery_raw_api.py, come
research_backend.py: le due versioni devono salvare e rileggere lo stato
nello stesso formato.
"""

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import research_backend as backend

MANIFEST = "manifest.json"


def subtopic_key(text: str) -> str | None:
    """Riconduce il sottotema scritto dal modello a uno di SUBTOPICS."""
    lowered = (text or "").lower()
    return next((s for s in backend.SUBTOPICS if s in lowered), None)


def _slug(key: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", key.lower()).strip("_")


def _write_atomic(path: Path, payload: dict) -> None:
    # CONCETTO 7bis (CONCETTI.md): si scrive in un file temporaneo e poi lo si
    # rinomina. Se il processo cade a metà scrittura, il manifest resta
    # quello di prima, non un JSON troncato.
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    os.replace(tmp, path)


def save_agent_state(state_dir: Path, key: str, result: dict) -> None:
    """Esporta il risultato di un agente e aggiorna il manifest."""
    state_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{_slug(key)}.json"
    _write_atomic(state_dir / filename, result)
    manifest = load_manifest(state_dir) or {"topic": backend.TOPIC, "completed": {}}
    manifest["completed"][key] = filename
    manifest["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _write_atomic(state_dir / MANIFEST, manifest)


def load_manifest(state_dir: Path) -> dict | None:
    path = state_dir / MANIFEST
    return json.loads(path.read_text()) if path.exists() else None


def load_completed(state_dir: Path) -> dict[str, dict]:
    """I risultati salvati, per sottotema, letti attraverso il manifest."""
    manifest = load_manifest(state_dir)
    if not manifest:
        return {}
    return {key: json.loads((state_dir / name).read_text()) for key, name in manifest["completed"].items()}


def missing(completed: dict[str, dict]) -> list[str]:
    return [s for s in backend.SUBTOPICS if s not in completed]


def resume_section(completed: dict[str, dict]) -> str:
    """Il blocco da aggiungere al prompt del coordinator alla ripartenza."""
    todo = missing(completed)
    return (
        "\n\nRESUMING AFTER A CRASH. A manifest lists the subtopics that are already researched; their saved JSON is below.\n"
        f"Do NOT delegate these again: {', '.join(completed)}.\n"
        f"Delegate only the missing subtopics: {', '.join(todo) or 'none'}.\n"
        "When you delegate to the synthesizer, pass the saved JSON below together with the new results.\n"
        "SAVED RESULTS:\n" + json.dumps(list(completed.values()), ensure_ascii=False)
    )


def parse_result(text: str) -> dict | None:
    """Il JSON finale di un ricercatore, anche se arriva dentro un blocco ```json."""
    try:
        data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    except ValueError:
        return None
    return data if isinstance(data, dict) and "subtopic" in data else None
