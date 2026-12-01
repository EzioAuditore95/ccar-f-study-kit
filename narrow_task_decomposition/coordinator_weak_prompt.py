"""Terza variante di questo task: decomposizione DINAMICA con un
coordinator guidato da un prompt DEBOLE — CONCETTO 10 (CONCETTI.md).

Stessa meccanica di `coordinator_strong_prompt.py` (stesso tool
`delegate_to_specialist`, stessi 4 candidati, stesso modello) — vedi
`coordination_sdk.py`, condiviso tra i due, per la parte identica. Qui
sotto c'è, letteralmente, l'unica cosa che cambia: il system prompt del
coordinator. Non dice nulla su COME decomporre il problema — non nomina
"decision dimension", non dà un numero indicativo di deleghe, non mette
in guardia contro la frammentazione. È il prompt che ci si aspetterebbe
di scrivere di getto, senza aver pensato al criterio discusso nel resto
di questo task.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.message_logger import configure_logging

from coordination_sdk import JOB_REQUIREMENTS, run_all

COORDINATOR_WEAK_SYSTEM_PROMPT = (
    "You are the coordinator of a candidate-screening system for a "
    f"'{JOB_REQUIREMENTS['title']}' role. You have a delegate_to_specialist "
    "tool available. Use it to delegate whatever parts of the evaluation "
    "you find useful, then call record_final_decision with your final "
    "hiring decision (reject / interview / strong_match) and a short "
    "rationale."
)


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run_all(COORDINATOR_WEAK_SYSTEM_PROMPT, label="prompt debole"))
