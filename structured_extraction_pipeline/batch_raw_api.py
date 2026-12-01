"""Estrazione in batch con la Message Batches API (solo API grezza).

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 5.

Solo versione raw: il Claude Agent SDK non espone la Message Batches API.
Il ciclo di vita completo:

1. una richiesta per documento, ciascuna con il proprio `custom_id`;
2. invio del batch e polling finché `processing_status` è "ended";
3. lettura dei risultati, correlati ai documenti tramite `custom_id` (non
   tramite l'ordine, che non è garantito);
4. validazione con lo stesso modello Pydantic di extraction_core.py;
5. nuovo invio SOLO dei documenti falliti, con una modifica mirata:
   chunking per quelli troppo lunghi, prompt di retry con l'errore
   specifico per quelli non validi.

Uso:
    python batch_raw_api.py --simulate   # client finto: nessuna API key, nessun costo
    python batch_raw_api.py              # Message Batches API vera (ANTHROPIC_API_KEY)

La modalità --simulate esegue lo stesso codice con un client che imita
l'API: due polling "in_progress", poi i risultati, con un documento
"troppo lungo" e un'estrazione non valida, per percorrere tutti i rami.
"""

import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import extraction_core as core
from pydantic import ValidationError
from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
SYSTEM_PROMPT = "You extract structured data from business documents. You never invent values that are not in the document."
EXTRACT_TOOL = {"name": "record_extraction", "description": "Record the structured data extracted from the document.",
                "input_schema": core.EXTRACTION_SCHEMA}
POLL_SECONDS = 60
CHUNK_CHARS = 400

log = raw_api_logger.logger


# ---------------------------------------------------------------- SLA
def max_submission_interval_hours(sla_hours: float, batch_window_hours: float = 24, safety_hours: float = 2) -> float:
    """CONCETTO 5 (CONCETTI.md): ogni quanto inviare un batch per rispettare
    lo SLA. Caso peggiore: un documento arriva subito dopo un invio,
    aspetta l'intervallo intero, poi fino a 24 ore di elaborazione. Con uno
    SLA di 30 ore: 30 - 24 - 2 di margine = al massimo 4 ore."""
    return sla_hours - batch_window_hours - safety_hours


# ---------------------------------------------------------------- richieste
def request_for(custom_id: str, prompt: str) -> dict:
    """CONCETTO 5 (CONCETTI.md): una richiesta del batch è una normale
    chiamata a messages.create, più un custom_id. È una chiamata SINGOLA:
    il batch non supporta il tool calling multi-turno (il modello non può
    chiamare un tool, ricevere il risultato e continuare). Qui va bene,
    perché il tool forzato serve solo a dare forma all'output."""
    return {
        "custom_id": custom_id,
        "params": {
            "model": MODEL,
            "max_tokens": 2048,
            "system": SYSTEM_PROMPT,
            "tools": [EXTRACT_TOOL],
            "tool_choice": {"type": "tool", "name": EXTRACT_TOOL["name"]},
            "messages": [{"role": "user", "content": prompt}],
        },
    }


def chunk_document(text: str, max_chars: int = CHUNK_CHARS) -> list[str]:
    """Divide un documento troppo lungo in pezzi lungo i paragrafi."""
    chunks, current = [], ""
    for paragraph in text.split("\n\n"):
        if current and len(current) + len(paragraph) > max_chars:
            chunks.append(current)
            current = ""
        current = f"{current}\n\n{paragraph}" if current else paragraph
    return chunks + ([current] if current else [])


# ---------------------------------------------------------------- ciclo di vita
def submit_and_wait(client, requests: list[dict]) -> str:
    batch = client.messages.batches.create(requests=requests)
    log.info("batch %s inviato con %d richieste", batch.id, len(requests))
    while True:
        batch = client.messages.batches.retrieve(batch.id)
        counts = batch.request_counts
        log.info("  stato=%s (in corso=%d, riuscite=%d, errori=%d)", batch.processing_status,
                 counts.processing, counts.succeeded, counts.errored)
        if batch.processing_status == "ended":
            return batch.id
        time.sleep(POLL_SECONDS if not getattr(client, "simulated", False) else 0)


def collect(client, batch_id: str, documents: dict[str, str]) -> tuple[dict, list[dict]]:
    """Legge i risultati e li classifica per custom_id.

    Restituisce le estrazioni valide e l'elenco dei fallimenti, ciascuno con
    il motivo e la modifica da applicare al nuovo invio.
    """
    valid, failures = {}, []
    for item in client.messages.batches.results(batch_id):
        doc_id = item.custom_id  # CONCETTO 5: la correlazione passa da qui
        result = item.result
        if result.type != "succeeded":
            message = getattr(getattr(result, "error", None), "message", result.type)
            fix = "chunk" if "too long" in str(message) else "resubmit"
            failures.append({"doc_id": doc_id, "reason": f"{result.type}: {message}", "fix": fix})
            continue
        extraction = next(b.input for b in result.message.content if b.type == "tool_use")
        try:
            core.ExtractedDocument.model_validate(extraction)
            valid[doc_id] = extraction
        except ValidationError as error:
            errors = core.validation_errors(error)
            failures.append({"doc_id": doc_id, "reason": f"validation: {errors}", "fix": "retry_prompt",
                             "failed": extraction, "errors": errors})
    return valid, failures


def resubmission_requests(failures: list[dict], documents: dict[str, str]) -> list[dict]:
    """Solo i documenti falliti, ciascuno con la modifica adatta al motivo."""
    requests = []
    for failure in failures:
        text = documents[failure["doc_id"]]
        if failure["fix"] == "chunk":
            for i, chunk in enumerate(chunk_document(text), start=1):
                requests.append(request_for(f"{failure['doc_id']}__chunk{i}", core.build_prompt(chunk)))
        elif failure["fix"] == "retry_prompt":
            prompt = core.build_retry_prompt(text, failure["failed"], failure["errors"])
            requests.append(request_for(failure["doc_id"], prompt))
        else:
            requests.append(request_for(failure["doc_id"], core.build_prompt(text)))
    return requests


def run(client) -> None:
    documents = core.load_documents()
    log.info("SLA di 30 ore con batch fino a 24 ore: inviare almeno ogni %.0f ore", max_submission_interval_hours(30))

    log.info("\n### Primo invio")
    batch_id = submit_and_wait(client, [request_for(doc_id, core.build_prompt(text)) for doc_id, text in documents.items()])
    valid, failures = collect(client, batch_id, documents)
    log.info("valide: %s", sorted(valid))
    for failure in failures:
        log.info("fallita: %s -> %s (modifica: %s)", failure["doc_id"], failure["reason"], failure["fix"])

    if failures:
        log.info("\n### Nuovo invio dei soli documenti falliti")
        retry_requests = resubmission_requests(failures, documents)
        log.info("richieste: %s", [r["custom_id"] for r in retry_requests])
        batch_id = submit_and_wait(client, retry_requests)
        more_valid, still_failing = collect(client, batch_id, documents)
        log.info("recuperate: %s", sorted(more_valid))
        log.info("ancora fallite: %s", [f["doc_id"] for f in still_failing] or "nessuna")
        # I chunk tornano con il custom_id "<doc>__chunkN": si ricollegano al
        # documento d'origine. Unire le estrazioni parziali di un documento
        # spezzato è un problema a sé, fuori dallo scopo di questo task.


# ---------------------------------------------------------------- client simulato
class SimulatedBatches:
    """Imita client.messages.batches: stessi metodi, stessi campi letti da
    run(). Le estrazioni vengono da ground_truth.json, con due guasti
    programmati per percorrere i rami di errore."""

    def __init__(self):
        self.truth = core.load_ground_truth()
        self.batches, self.polls = {}, {}

    def create(self, requests):
        batch_id = f"msgbatch_sim_{len(self.batches) + 1}"
        self.batches[batch_id] = [r["custom_id"] for r in requests]
        self.polls[batch_id] = 0
        return SimpleNamespace(id=batch_id)

    def retrieve(self, batch_id):
        self.polls[batch_id] += 1
        n = len(self.batches[batch_id])
        ended = self.polls[batch_id] > 2
        errored = 1 if ended and batch_id == "msgbatch_sim_1" and "inv_002" in self.batches[batch_id] else 0
        counts = SimpleNamespace(processing=0 if ended else n, succeeded=n - errored if ended else 0, errored=errored)
        return SimpleNamespace(id=batch_id, processing_status="ended" if ended else "in_progress", request_counts=counts)

    def results(self, batch_id):
        first_batch = batch_id == "msgbatch_sim_1"
        for custom_id in self.batches[batch_id]:
            doc_id = custom_id.split("__")[0]
            if first_batch and doc_id == "inv_002":
                error = SimpleNamespace(message="prompt is too long: 250000 tokens > 200000 maximum")
                yield SimpleNamespace(custom_id=custom_id, result=SimpleNamespace(type="errored", error=error))
                continue
            extraction = self._extraction(doc_id)
            if first_batch and doc_id == "rcpt_001":
                extraction["document_date"] = "21/09/2026"  # formato sbagliato: il retry lo corregge
            block = SimpleNamespace(type="tool_use", input=extraction)
            yield SimpleNamespace(custom_id=custom_id, result=SimpleNamespace(type="succeeded", message=SimpleNamespace(content=[block])))

    def _extraction(self, doc_id: str) -> dict:
        t = self.truth[doc_id]
        total = t["stated_total"]
        return {
            "document_type": t["document_type"], "document_type_detail": "credit note" if t["document_type"] == "other" else None,
            "issuer": "simulated", "document_date": t["document_date"], "vat_number": t["vat_number"], "currency": "EUR",
            "line_items": [], "stated_total": total, "calculated_total": None, "conflict_detected": t["conflict_detected"],
            "renewal_date": t["renewal_date"], "field_confidence": {name: 0.9 for name in core.CONFIDENCE_FIELDS},
        }


def simulated_client():
    return SimpleNamespace(messages=SimpleNamespace(batches=SimulatedBatches()), simulated=True)


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    if "--simulate" in sys.argv[1:]:
        run(simulated_client())
    else:
        import anthropic

        run(anthropic.Anthropic())
