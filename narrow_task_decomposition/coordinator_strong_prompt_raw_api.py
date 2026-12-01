"""Gemello raw API di `coordinator_strong_prompt.py` — CONCETTO 16
(CONCETTI.md). Stessa meccanica di `coordinator_weak_prompt_raw_api.py`
(importata da `coordination_raw_api.py`); l'unica differenza è il system
prompt del coordinator qui sotto, identico a quello della versione SDK —
lo stesso criterio "decision dimension" reso esplicito e operativo.

Richiede ANTHROPIC_API_KEY nell'ambiente.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared import raw_api_logger

from coordination_raw_api import JOB_REQUIREMENTS, REQUIRED_SKILLS, run_all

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
    raw_api_logger.configure_logging()
    asyncio.run(run_all(COORDINATOR_STRONG_SYSTEM_PROMPT, label="prompt forte"))
