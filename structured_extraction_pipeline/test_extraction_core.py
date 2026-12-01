"""Test offline di extraction_core.py: nessuna chiamata a Claude.

Lancio: python test_extraction_core.py (oppure pytest).
"""

import asyncio
import copy

import extraction_core as core
from pydantic import ValidationError

GOOD = {
    "document_type": "invoice", "document_type_detail": None, "issuer": "Ferramenta Colombo S.r.l.",
    "document_date": "2026-09-14", "vat_number": "IT01234567890", "currency": "EUR",
    "line_items": [
        {"description": "Viti", "quantity": 10, "unit_price": "3.50", "amount": "35.00"},
        {"description": "Tasselli", "quantity": 5, "unit_price": "4.20", "amount": "21.00"},
        {"description": "Trapano", "quantity": 1, "unit_price": "89.00", "amount": "89.00"},
    ],
    "stated_total": "145.00", "calculated_total": "145.00", "conflict_detected": False, "renewal_date": None,
    "field_confidence": {name: 0.95 for name in core.CONFIDENCE_FIELDS},
}


def variant(**changes) -> dict:
    data = copy.deepcopy(GOOD)
    data.update(changes)
    return data


def errors_of(data: dict) -> str:
    try:
        core.ExtractedDocument.model_validate(data)
    except ValidationError as error:
        return " | ".join(core.validation_errors(error))
    return ""


def test_valid_extraction_passes():
    assert errors_of(GOOD) == ""


def test_date_in_wrong_format_is_a_semantic_error():
    assert "YYYY-MM-DD" in errors_of(variant(document_date="12 marzo 2026"))


def test_wrong_sum_of_line_items_is_caught():
    assert "sum to 145.00" in errors_of(variant(calculated_total="150.00"))


def test_conflict_flag_must_match_the_totals():
    assert "differ" in errors_of(variant(stated_total="155.00"))
    assert errors_of(variant(stated_total="155.00", conflict_detected=True)) == ""


def test_other_needs_a_detail():
    assert "document_type_detail" in errors_of(variant(document_type="other"))


def test_null_vat_is_valid_because_the_field_is_nullable():
    assert errors_of(variant(vat_number=None)) == ""


def test_retry_sends_the_specific_error_and_succeeds():
    prompts = []
    answers = [variant(document_date="12 marzo 2026"), GOOD]

    async def fake_extract(prompt: str) -> dict:
        prompts.append(prompt)
        return answers.pop(0)

    record = asyncio.run(core.extract_with_retry("inv_x", "doc text", fake_extract))
    assert record["valid"] and record["attempts"] == 2
    # Il secondo prompt contiene l'estrazione fallita e l'errore preciso.
    assert "12 marzo 2026" in prompts[1] and "YYYY-MM-DD" in prompts[1]


def test_retry_gives_up_after_max_retries():
    async def always_wrong(prompt: str) -> dict:
        return variant(calculated_total="999.00")

    record = asyncio.run(core.extract_with_retry("inv_x", "doc text", always_wrong))
    assert not record["valid"] and record["attempts"] == core.MAX_RETRIES + 1
    assert core.review_reasons(record) == ["validation failed after retries"]


def test_review_routing_reasons():
    ok = {"doc_id": "a", "valid": True, "extraction": GOOD}
    assert core.review_reasons(ok) == []
    low = {"doc_id": "b", "valid": True, "extraction": variant(field_confidence={**GOOD["field_confidence"], "vat_number": 0.4})}
    assert "low confidence" in core.review_reasons(low)[0]
    conflict = {"doc_id": "c", "valid": True, "extraction": variant(stated_total="155.00", conflict_detected=True)}
    assert core.review_reasons(conflict) == ["source totals disagree"]


def test_aggregate_accuracy_can_hide_a_weak_segment():
    rows = [{"doc_type": "invoice", "field": "f", "correct": True}] * 9 + [{"doc_type": "contract", "field": "f", "correct": False}]
    assert core.accuracy_by(rows, "doc_type") == {"contract": (0, 1), "invoice": (9, 9)}


def test_stratified_sample_takes_one_per_document_type():
    truth = {"i1": {"document_type": "invoice"}, "i2": {"document_type": "invoice"}, "r1": {"document_type": "receipt"}}
    records = [{"doc_id": d, "valid": True, "extraction": GOOD} for d in truth]
    sample = core.stratified_sample(records, truth)
    assert len(sample) == 2 and "r1" in sample


def test_calibration_picks_the_lowest_threshold_meeting_the_target():
    pairs = [(0.5, False), (0.7, False), (0.8, True), (0.9, True), (0.95, True)]
    assert core.calibrate_threshold(pairs, target_precision=0.95) == 0.8
    assert core.calibrate_threshold([(0.9, False)], 0.95) is None


def test_schema_and_model_have_the_same_fields():
    assert set(core.EXTRACTION_SCHEMA["properties"]) == set(core.ExtractedDocument.model_fields)


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
