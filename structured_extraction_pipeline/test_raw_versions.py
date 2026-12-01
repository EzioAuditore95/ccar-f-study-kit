"""Test offline delle parti specifiche dell'API grezza: estrazione con tool
forzato (client finto) e logica del batch (SLA, chunking, nuovo invio).

Lancio: python test_raw_versions.py (oppure pytest).
"""

import asyncio
from types import SimpleNamespace

import batch_raw_api as batch
import extract_raw_api as raw


class FakeAsyncMessages:
    def __init__(self, extraction: dict):
        self.extraction = extraction
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        block = SimpleNamespace(type="tool_use", input=self.extraction)
        return SimpleNamespace(content=[block], usage=None)


def test_raw_extract_forces_the_extraction_tool_and_returns_its_input():
    messages = FakeAsyncMessages({"document_type": "invoice"})
    extract = raw.make_extract(SimpleNamespace(messages=messages))
    assert asyncio.run(extract("prompt")) == {"document_type": "invoice"}
    call = messages.calls[0]
    assert call["tool_choice"] == {"type": "tool", "name": "record_extraction"}
    assert call["tools"][0]["input_schema"] is raw.core.EXTRACTION_SCHEMA


def test_submission_interval_for_a_30_hour_sla():
    assert batch.max_submission_interval_hours(30) == 4


def test_chunking_keeps_all_text_and_respects_paragraphs():
    text = "\n\n".join(f"paragraph {i} " + "x" * 150 for i in range(5))
    chunks = batch.chunk_document(text, max_chars=400)
    assert len(chunks) > 1
    assert "\n\n".join(chunks) == text


def test_only_failed_documents_are_resubmitted_with_the_right_fix():
    documents = {"a": "short doc", "b": "p1 " + "x" * 300 + "\n\n" + "p2 " + "y" * 300}
    failures = [
        {"doc_id": "b", "fix": "chunk"},
        {"doc_id": "a", "fix": "retry_prompt", "failed": {"document_date": "21/09/2026"}, "errors": ["document_date: bad"]},
    ]
    requests = batch.resubmission_requests(failures, documents)
    ids = [r["custom_id"] for r in requests]
    assert ids == ["b__chunk1", "b__chunk2", "a"]
    retry_prompt = requests[-1]["params"]["messages"][0]["content"]
    assert "21/09/2026" in retry_prompt and "document_date: bad" in retry_prompt


def test_simulated_batch_end_to_end_recovers_every_document():
    client = batch.simulated_client()
    documents = batch.core.load_documents()
    first = batch.submit_and_wait(client, [batch.request_for(d, "p") for d in documents])
    valid, failures = batch.collect(client, first, documents)
    assert {f["doc_id"] for f in failures} == {"inv_002", "rcpt_001"}
    second = batch.submit_and_wait(client, batch.resubmission_requests(failures, documents))
    recovered, still = batch.collect(client, second, documents)
    assert not still and "rcpt_001" in recovered


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
