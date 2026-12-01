"""Terza variante di questo task: decomposizione DINAMICA con un
coordinator guidato da un prompt FORTE — CONCETTO 10 (CONCETTI.md).

Stessa meccanica di `coordinator_weak_prompt.py` (stesso tool
`delegate_to_specialist`, stessi 4 candidati, stesso modello, importati
insieme da `coordination_sdk.py`) — l'unica differenza è il system
prompt qui sotto, che rende ESPLICITO e operativo il criterio della
"decision dimension" discusso nel resto di questo task (CONCETTI.md,
sezione 1): non un divieto generico ("non frammentare"), ma un elenco
concreto delle dimensioni attese per QUESTO ruolo, più l'istruzione
esplicita di non spezzarle mai in deleghe separate.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.message_logger import configure_logging

from coordination_sdk import JOB_REQUIREMENTS, REQUIRED_SKILLS, run_all

COORDINATOR_STRONG_SYSTEM_PROMPT = (
    "You are the coordinator of a candidate-screening system for a "
    f"'{JOB_REQUIREMENTS['title']}' role (required skills: "
    f"{', '.join(REQUIRED_SKILLS)}; minimum "
    f"{JOB_REQUIREMENTS['min_years_experience']} years experience).\n\n"
    "Before delegating anything, identify the independent DECISION "
    "DIMENSIONS this evaluation actually needs — an axis of judgment "
    "that requires its own coherent read of the whole resume. For a role "
    "like this, that is typically:\n"
    "1. Skill fit — whether ALL required skills are genuinely "
    "demonstrated, read together (not skill by skill).\n"
    "2. Seniority fit — years of experience AND actual scope/"
    "responsibilities read TOGETHER, never split (a job title alone is "
    "not reliable evidence of seniority).\n"
    "3. Risk — concerning signals (gaps, job-hopping, inconsistent "
    "dates) correlated across the WHOLE timeline, not checked one at a "
    "time.\n\n"
    "Delegate to delegate_to_specialist ONCE per decision dimension that "
    "is still genuinely unclear — never delegate a single isolated fact "
    "or keyword, and never split one decision dimension (like years vs. "
    "scope) into separate delegations: the specialist evaluating one "
    "piece will not see what another delegation already found. Use the "
    "minimum number of delegations that still covers every dimension you "
    "need. When you have enough findings, call record_final_decision "
    "with your final hiring decision (reject / interview / strong_match) "
    "and a short rationale."
)


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run_all(COORDINATOR_STRONG_SYSTEM_PROMPT, label="prompt forte"))
