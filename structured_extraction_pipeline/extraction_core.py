"""Parte comune della pipeline di estrazione, condivisa da extract.py (SDK),
extract_raw_api.py e batch_raw_api.py.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Perché un modulo condiviso (eccezione motivata, come scoring.py di
narrow_task_decomposition/): lo schema, la validazione, il ciclo di retry e
l'instradamento alla revisione umana devono essere IDENTICI nelle tre
versioni. Cambia solo il meccanismo con cui si ottiene l'output
strutturato (output_format nell'SDK, tool_use forzato nell'API grezza,
richieste in batch).

Nessuna dipendenza da claude_agent_sdk o anthropic: si testa offline
(test_extraction_core.py).
"""

import json
import random
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Awaitable, Callable, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

HERE = Path(__file__).resolve().parent
DOCUMENTS_DIR = HERE / "documents"
CONFIDENCE_THRESHOLD = 0.8
MAX_RETRIES = 2
CONFIDENCE_FIELDS = ["document_type", "document_date", "vat_number", "stated_total", "renewal_date"]
EVALUATED_FIELDS = ["document_type", "document_date", "vat_number", "stated_total", "renewal_date", "conflict_detected"]


# ---------------------------------------------------------------- schema
# CONCETTO 1 (CONCETTI.md): lo schema JSON che il modello deve rispettare.
# - enum con "other" + un campo di dettaglio per i documenti non previsti;
# - campi nullable (["string", "null"]) per ciò che può mancare dalla fonte:
#   un campo obbligatorio e non nullable costringerebbe il modello a
#   inventare un valore;
# - calculated_total accanto a stated_total, e conflict_detected, per far
#   emergere le incongruenze della fonte invece di nasconderle.
NULLABLE_STRING = {"type": ["string", "null"]}

EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "document_type": {"type": "string", "enum": ["invoice", "receipt", "contract", "other"]},
        "document_type_detail": {**NULLABLE_STRING, "description": "Required when document_type is 'other': what kind of document it is. Null otherwise."},
        "issuer": {"type": "string", "description": "Who issued the document: seller, provider or consultant."},
        "document_date": {"type": "string", "description": "Issue or signing date, in ISO format YYYY-MM-DD."},
        "vat_number": {**NULLABLE_STRING, "description": "The issuer's VAT number exactly as written, or null if it does not appear in THIS document."},
        "currency": {**NULLABLE_STRING, "description": "ISO 4217 code, e.g. EUR."},
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "description": {"type": "string"},
                    "quantity": {"type": "number"},
                    "unit_price": {"type": "string", "description": "Decimal string, e.g. '3.50'."},
                    "amount": {"type": "string", "description": "Decimal string, e.g. '35.00'."},
                },
                "required": ["description", "quantity", "unit_price", "amount"],
            },
        },
        "stated_total": {**NULLABLE_STRING, "description": "The total exactly as stated in the document, as a decimal string, or null if the document states none."},
        "calculated_total": {**NULLABLE_STRING, "description": "The sum of line_items amounts, computed by you, or null if there are no line items."},
        "conflict_detected": {"type": "boolean", "description": "True if stated_total and calculated_total are both present and differ."},
        "renewal_date": {**NULLABLE_STRING, "description": "Automatic renewal date in YYYY-MM-DD, or null if the document has no renewal clause."},
        "field_confidence": {
            "type": "object",
            "description": "Your confidence from 0 to 1 that each field is correct.",
            "properties": {name: {"type": "number"} for name in CONFIDENCE_FIELDS},
            "required": CONFIDENCE_FIELDS,
        },
    },
    "required": ["document_type", "document_type_detail", "issuer", "document_date", "vat_number", "currency",
                 "line_items", "stated_total", "calculated_total", "conflict_detected", "renewal_date", "field_confidence"],
}


# ---------------------------------------------------------------- validazione
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _decimal(value: str | None, field_name: str) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        raise ValueError(f"{field_name} must be a decimal string like '12.50', got {value!r}")


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: str
    amount: str

    @field_validator("unit_price", "amount")
    @classmethod
    def decimal_string(cls, value: str, info) -> str:
        _decimal(value, info.field_name)
        return value


class ExtractedDocument(BaseModel):
    """CONCETTO 2 (CONCETTI.md): la validazione SEMANTICA, che lo schema JSON
    non può fare. Lo schema garantisce la forma (tipi, enum, campi presenti);
    questi controlli verificano che i valori abbiano senso insieme."""

    document_type: Literal["invoice", "receipt", "contract", "other"]
    document_type_detail: str | None
    issuer: str
    document_date: str
    vat_number: str | None
    currency: str | None
    line_items: list[LineItem]
    stated_total: str | None
    calculated_total: str | None
    conflict_detected: bool
    renewal_date: str | None
    field_confidence: dict[str, float] = Field(default_factory=dict)

    @field_validator("document_date", "renewal_date")
    @classmethod
    def iso_date(cls, value: str | None, info) -> str | None:
        if value is None:
            return value
        if not ISO_DATE.match(value):
            raise ValueError(f"{info.field_name} must be YYYY-MM-DD, got {value!r}")
        date.fromisoformat(value)
        return value

    @field_validator("stated_total", "calculated_total")
    @classmethod
    def total_is_decimal(cls, value: str | None, info) -> str | None:
        _decimal(value, info.field_name)
        return value

    @model_validator(mode="after")
    def consistent(self) -> "ExtractedDocument":
        if self.document_type == "other" and not self.document_type_detail:
            raise ValueError("document_type is 'other' but document_type_detail is empty: say what kind of document it is")
        if self.line_items:
            total = sum(Decimal(item.amount) for item in self.line_items)
            calculated = _decimal(self.calculated_total, "calculated_total")
            if calculated is None or abs(calculated - total) > Decimal("0.01"):
                raise ValueError(f"calculated_total is {self.calculated_total!r} but the line_items amounts sum to {total}")
        stated = _decimal(self.stated_total, "stated_total")
        calculated = _decimal(self.calculated_total, "calculated_total")
        if stated is not None and calculated is not None:
            differ = abs(stated - calculated) > Decimal("0.01")
            if differ != self.conflict_detected:
                raise ValueError(
                    f"conflict_detected is {self.conflict_detected} but stated_total {stated} and "
                    f"calculated_total {calculated} {'differ' if differ else 'match'}"
                )
        missing = [name for name in CONFIDENCE_FIELDS if name not in self.field_confidence]
        if missing:
            raise ValueError(f"field_confidence is missing {missing}")
        return self


# ---------------------------------------------------------------- prompt
# CONCETTO 3 (CONCETTI.md): esempi few-shot su formati DIVERSI da quelli
# più comuni (testo narrativo invece di tabella, un campo assente, un tipo
# di documento fuori dall'enum). Mostrano il comportamento atteso nei casi
# ambigui, non la forma dell'output, che è già garantita dallo schema.
FEW_SHOT = """Examples of the expected judgement (not of the documents you will see):

Example A, narrative text, VAT number missing:
"Dear client, as agreed we invoice you EUR 90 for two hours of piano tuning done on 3 May 2026. Kind regards, Marco Leoni."
-> document_type "invoice", document_date "2026-05-03", vat_number null (it is not in the text: never guess it),
   line_items [{"description": "Piano tuning", "quantity": 2, "unit_price": "45.00", "amount": "90.00"}],
   stated_total "90.00", calculated_total "90.00", conflict_detected false.

Example B, a document outside the categories:
"QUOTE No. 12 - Garden fence installation, valid 30 days, total EUR 1,200.00"
-> document_type "other", document_type_detail "quote", line_items [] and calculated_total null.

Example C, totals that disagree in the source:
lines of 10.00 and 15.00, "TOTAL 30.00"
-> stated_total "30.00", calculated_total "25.00", conflict_detected true. Report both values as written; do not fix the document."""

INSTRUCTIONS = """Extract the structured data of the document below.
Rules:
- Dates in YYYY-MM-DD, whatever format the document uses.
- Use null for any field that does not appear in the document. Never infer or invent a value.
- calculated_total is YOUR sum of the line_items amounts; stated_total is what the document says.
- field_confidence: for each listed field, how sure you are it is correct (0 to 1). Use low values when the text is ambiguous."""


def build_prompt(document_text: str, few_shot: bool = True) -> str:
    parts = [INSTRUCTIONS]
    if few_shot:
        parts.append(FEW_SHOT)
    parts.append(f"<document>\n{document_text}\n</document>")
    return "\n\n".join(parts)


def build_retry_prompt(document_text: str, failed: dict, errors: list[str], few_shot: bool = True) -> str:
    """CONCETTO 4 (CONCETTI.md): il retry porta TRE cose: il documento
    originale, l'estrazione fallita e gli errori di validazione specifici.
    Senza l'errore specifico, il modello rifarebbe la stessa estrazione."""
    return (
        build_prompt(document_text, few_shot)
        + "\n\nYour previous extraction of this document failed validation.\n"
        + f"<previous_extraction>\n{json.dumps(failed, ensure_ascii=False)}\n</previous_extraction>\n"
        + "Validation errors to fix:\n" + "\n".join(f"- {e}" for e in errors)
        + "\nReturn a corrected extraction. If a value is genuinely absent from the document, use null."
    )


def validation_errors(error: ValidationError) -> list[str]:
    return [f"{'.'.join(str(p) for p in e['loc']) or 'document'}: {e['msg']}" for e in error.errors()]


# ---------------------------------------------------------------- retry
ExtractFn = Callable[[str], Awaitable[dict]]


async def extract_with_retry(doc_id: str, document_text: str, extract: ExtractFn, few_shot: bool = True) -> dict:
    """CONCETTO 4 (CONCETTI.md): estrazione -> validazione Pydantic -> retry
    con feedback, al massimo MAX_RETRIES volte.

    `extract` è l'unica parte che cambia fra SDK e API grezza: riceve un
    prompt e restituisce un dizionario conforme allo schema JSON.
    """
    record = {"doc_id": doc_id, "attempts": 0, "errors": [], "extraction": None, "valid": False}
    prompt = build_prompt(document_text, few_shot)
    for attempt in range(MAX_RETRIES + 1):
        record["attempts"] = attempt + 1
        raw = await extract(prompt)
        record["extraction"] = raw
        try:
            ExtractedDocument.model_validate(raw)
            record["valid"] = True
            return record
        except ValidationError as error:
            errors = validation_errors(error)
            record["errors"].append(errors)
            prompt = build_retry_prompt(document_text, raw, errors, few_shot)
    return record


# ---------------------------------------------------------------- revisione umana
def review_reasons(record: dict, threshold: float = CONFIDENCE_THRESHOLD) -> list[str]:
    """CONCETTO 6 (CONCETTI.md): perché un'estrazione va a un revisore umano.
    Lista vuota = può essere approvata in automatico."""
    if not record["valid"]:
        return ["validation failed after retries"]
    extraction = record["extraction"]
    reasons = []
    if extraction["conflict_detected"]:
        reasons.append("source totals disagree")
    if extraction["document_type"] == "other":
        reasons.append(f"unexpected document type: {extraction['document_type_detail']}")
    low = [f for f, c in extraction["field_confidence"].items() if c < threshold]
    if low:
        reasons.append(f"low confidence on {low}")
    return reasons


# ---------------------------------------------------------------- valutazione
def load_documents() -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(DOCUMENTS_DIR.glob("*.txt"))}


def load_ground_truth() -> dict:
    return json.loads((HERE / "ground_truth.json").read_text(encoding="utf-8"))


def _same(field_name: str, got, expected) -> bool:
    if field_name == "stated_total" and got is not None and expected is not None:
        return Decimal(got) == Decimal(expected)
    return got == expected


def field_outcomes(records: list[dict], truth: dict) -> list[dict]:
    """Una riga per (documento, campo): corretto o no, con la confidenza
    dichiarata. È la base di tutte le analisi qui sotto."""
    rows = []
    for record in records:
        extraction = record["extraction"] or {}
        expected = truth[record["doc_id"]]
        for name in EVALUATED_FIELDS:
            rows.append({
                "doc_id": record["doc_id"],
                "doc_type": expected["document_type"],
                "field": name,
                "correct": _same(name, extraction.get(name), expected[name]),
                "confidence": extraction.get("field_confidence", {}).get(name),
            })
    return rows


def accuracy_by(rows: list[dict], key: str) -> dict[str, tuple[int, int]]:
    """CONCETTO 7 (CONCETTI.md): accuratezza per segmento (tipo di documento
    o campo). La media complessiva può nascondere un segmento debole."""
    groups: dict[str, list[bool]] = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row["correct"])
    return {k: (sum(v), len(v)) for k, v in sorted(groups.items())}


def stratified_sample(records: list[dict], truth: dict, per_stratum: int = 1, seed: int = 0) -> list[str]:
    """CONCETTO 7 (CONCETTI.md): fra le estrazioni approvate in automatico,
    un campione casuale PER TIPO DI DOCUMENTO da far rivedere comunque. Senza
    campione, gli errori ad alta confidenza non vengono mai misurati."""
    rng = random.Random(seed)
    strata: dict[str, list[str]] = defaultdict(list)
    for record in records:
        if not review_reasons(record):
            strata[truth[record["doc_id"]]["document_type"]].append(record["doc_id"])
    sample = []
    for doc_type in sorted(strata):
        ids = sorted(strata[doc_type])
        sample += rng.sample(ids, min(per_stratum, len(ids)))
    return sample


def calibrate_threshold(pairs: list[tuple[float, bool]], target_precision: float = 0.95) -> float | None:
    """CONCETTO 7 (CONCETTI.md): la soglia di confidenza più bassa che, su un
    set di validazione ETICHETTATO, mantiene la precisione richiesta fra i
    valori sopra soglia. Restituisce None se nessuna soglia basta."""
    for threshold in sorted({c for c, _ in pairs}):
        above = [ok for c, ok in pairs if c >= threshold]
        if above and sum(above) / len(above) >= target_precision:
            return threshold
    return None


# ---------------------------------------------------------------- report
def report(records: list[dict], few_shot: bool, cost: float, logger, label: str) -> None:
    """Stampa esito per documento, accuratezza per segmento, revisione umana e
    campionamento, e salva i risultati in logs/. Usata da tutte le versioni."""
    truth = load_ground_truth()
    logger.info("\n=== Estrazione %s esempi few-shot, %d documenti, costo $%.4f",
                "CON" if few_shot else "SENZA", len(records), cost)

    logger.info("\n--- Per documento (CONCETTI 2, 4, 6)")
    for record in records:
        extraction = record["extraction"] or {}
        reasons = review_reasons(record)
        logger.info("%-9s tentativi=%d valida=%s tipo=%s data=%s iva=%s totale=%s/%s conflitto=%s rinnovo=%s -> %s",
                    record["doc_id"], record["attempts"], record["valid"], extraction.get("document_type"),
                    extraction.get("document_date"), extraction.get("vat_number"), extraction.get("stated_total"),
                    extraction.get("calculated_total"), extraction.get("conflict_detected"),
                    extraction.get("renewal_date"), "REVISIONE: " + "; ".join(reasons) if reasons else "automatica")
        for i, errors in enumerate(record["errors"], start=1):
            logger.info("          errori al tentativo %d: %s", i, errors)

    rows = field_outcomes(records, truth)
    correct = sum(r["correct"] for r in rows)
    logger.info("\n--- Accuratezza (CONCETTO 7): complessiva %d/%d = %.0f%%", correct, len(rows), 100 * correct / len(rows))
    for heading, key in (("per tipo di documento", "doc_type"), ("per campo", "field")):
        parts = [f"{k} {ok}/{n}" for k, (ok, n) in accuracy_by(rows, key).items()]
        logger.info("%s: %s", heading, ", ".join(parts))
    for row in rows:
        if not row["correct"]:
            got = next(r["extraction"] or {} for r in records if r["doc_id"] == row["doc_id"]).get(row["field"])
            logger.info("  errore: %s.%s = %r, atteso %r (confidenza %s)", row["doc_id"], row["field"], got,
                        truth[row["doc_id"]][row["field"]], row["confidence"])

    logger.info("\n--- Revisione umana e campionamento (CONCETTI 6-7)")
    auto = [r["doc_id"] for r in records if not review_reasons(r)]
    logger.info("approvate in automatico: %s", auto)
    logger.info("campione stratificato da rivedere comunque: %s", stratified_sample(list(records), truth))
    pairs = [(r["confidence"], r["correct"]) for r in rows if r["confidence"] is not None]
    logger.info("soglia calibrata su questo set etichettato (precisione 95%%): %s", calibrate_threshold(pairs))

    out = HERE / "logs" / f"results_{label}_{'few_shot' if few_shot else 'no_few_shot'}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2))
    logger.info("risultati completi salvati in %s", out)
