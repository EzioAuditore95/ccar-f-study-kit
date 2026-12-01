"""Pipeline di estrazione strutturata con il Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Per ogni documento di documents/: estrazione con output strutturato
(`output_format`), validazione semantica con Pydantic, retry con feedback
se la validazione fallisce, instradamento alla revisione umana. Alla fine,
misura contro ground_truth.json: accuratezza per campo e per tipo di
documento, campione stratificato, soglia di confidenza calibrata.

Uso:
    python extract.py                 # con esempi few-shot
    python extract.py --no-few-shot   # stesso prompt, senza esempi (confronto)

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, query

import extraction_core as core
from shared.message_logger import configure_logging, logger

MODEL = "claude-haiku-4-5"
SYSTEM_PROMPT = "You extract structured data from business documents. You never invent values that are not in the document."

# CONCETTO 1 (CONCETTI.md): nell'SDK l'output strutturato si chiede con
# output_format. Il motore lo realizza con un tool interno
# (StructuredOutput) che può richiedere 2 turni: max_turns=1 fallirebbe
# (lezione di multi_agent_orchestration_parallel/).
OPTIONS = ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT,
    model=MODEL,
    tools=[],
    output_format={"type": "json_schema", "schema": core.EXTRACTION_SCHEMA},
    max_turns=4,
)

COSTS: list[float] = []


async def extract(prompt: str) -> dict:
    """L'unica funzione specifica dell'SDK: un prompt dentro, un dizionario
    conforme allo schema fuori. Tutto il resto sta in extraction_core.py."""
    async for message in query(prompt=prompt, options=OPTIONS):
        if type(message).__name__ == "ResultMessage":
            COSTS.append(message.total_cost_usd or 0.0)
            if message.structured_output is None:
                raise RuntimeError(f"Nessun output strutturato ({message.subtype})")
            # Già un dizionario validato contro lo schema JSON: niente json.loads.
            return message.structured_output
    raise RuntimeError("La sessione è terminata senza ResultMessage")


async def run(few_shot: bool) -> list[dict]:
    documents = core.load_documents()
    # I documenti sono indipendenti: si elaborano in parallelo.
    return await asyncio.gather(
        *(core.extract_with_retry(doc_id, text, extract, few_shot) for doc_id, text in documents.items())
    )


if __name__ == "__main__":
    few_shot = "--no-few-shot" not in sys.argv[1:]
    configure_logging()
    records = asyncio.run(run(few_shot))
    core.report(records, few_shot, sum(COSTS), logger, "sdk")
