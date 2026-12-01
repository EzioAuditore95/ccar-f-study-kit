"""Gemello raw API di `coordinator_weak_prompt.py` — CONCETTO 16
(CONCETTI.md). Stessa meccanica di `coordinator_strong_prompt_raw_api.py`
(importata da `coordination_raw_api.py`); l'unica differenza è il system
prompt del coordinator qui sotto, identico a quello della versione SDK.

Richiede ANTHROPIC_API_KEY nell'ambiente.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared import raw_api_logger

from coordination_raw_api import JOB_REQUIREMENTS, run_all

COORDINATOR_WEAK_SYSTEM_PROMPT = (
    "You are the coordinator of a candidate-screening system for a "
    f"'{JOB_REQUIREMENTS['title']}' role. You have a delegate_to_specialist "
    "tool available. Use it to delegate whatever parts of the evaluation "
    "you find useful, then call record_final_decision with your final "
    "hiring decision (reject / interview / strong_match) and a short "
    "rationale."
)


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    asyncio.run(run_all(COORDINATOR_WEAK_SYSTEM_PROMPT, label="prompt debole"))
