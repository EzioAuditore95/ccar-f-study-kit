"""Stessa pipeline di extract.py, con l'API Anthropic "raw" (pacchetto
`anthropic`) invece del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 8 per il
confronto diretto con extract.py.

L'unica differenza sta in extract(): qui l'output strutturato si ottiene
con un tool il cui input_schema È lo schema di estrazione, e con
tool_choice FORZATO su quel tool. Il modello non può rispondere a parole:
deve chiamare il tool, e l'input della chiamata è l'estrazione. Validazione,
retry, revisione umana e misure sono le stesse di extract.py
(extraction_core.py).

Uso:
    python extract_raw_api.py
    python extract_raw_api.py --no-few-shot

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK, il pacchetto `anthropic` grezzo non eredita la sessione della CLI.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import extraction_core as core
from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
SYSTEM_PROMPT = "You extract structured data from business documents. You never invent values that are not in the document."

# CONCETTO 1 (CONCETTI.md): lo schema di estrazione diventa l'input_schema di
# un tool. Il tool non "fa" niente: esiste per dare forma all'output.
EXTRACT_TOOL = {
    "name": "record_extraction",
    "description": "Record the structured data extracted from the document.",
    "input_schema": core.EXTRACTION_SCHEMA,
}
FORCED = {"type": "tool", "name": EXTRACT_TOOL["name"]}

COSTS_TOKENS: list[tuple[int, int]] = []


def make_extract(client):
    async def extract(prompt: str) -> dict:
        response = await client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=[EXTRACT_TOOL],
            # CONCETTO 1 (CONCETTI.md): tool_choice forzato. Con "auto" il
            # modello potrebbe rispondere in testo; con "any" dovrebbe usare
            # UN tool fra quelli dati (utile con più schemi possibili); qui ce
            # n'è uno solo e lo imponiamo per nome.
            tool_choice=FORCED,
            messages=[{"role": "user", "content": prompt}],
        )
        if response.usage:
            COSTS_TOKENS.append((response.usage.input_tokens, response.usage.output_tokens))
        block = next(b for b in response.content if b.type == "tool_use")
        # L'input del tool è già un dizionario conforme allo schema JSON.
        return block.input

    return extract


async def run(client, few_shot: bool) -> list[dict]:
    extract = make_extract(client)
    documents = core.load_documents()
    return await asyncio.gather(
        *(core.extract_with_retry(doc_id, text, extract, few_shot) for doc_id, text in documents.items())
    )


if __name__ == "__main__":
    import anthropic

    few_shot = "--no-few-shot" not in sys.argv[1:]
    raw_api_logger.configure_logging()
    # Client ASINCRONO: con il client sincrono asyncio.gather eseguirebbe le
    # chiamate una dopo l'altra (lezione di multi_agent_orchestration_parallel/).
    records = asyncio.run(run(anthropic.AsyncAnthropic(), few_shot))
    tokens_in = sum(i for i, _ in COSTS_TOKENS)
    tokens_out = sum(o for _, o in COSTS_TOKENS)
    raw_api_logger.logger.info("token totali: input=%d output=%d (l'API grezza non calcola un costo in $)", tokens_in, tokens_out)
    core.report(records, few_shot, 0.0, raw_api_logger.logger, "raw")
