"""Test offline dell'orchestrazione di research_raw_api.py, con un client
finto che risponde in base al system prompt (coordinator, ricercatore,
sintetizzatore).

Non verifica le scelte del modello: verifica che il NOSTRO codice lanci in
parallelo le deleghe della stessa risposta, tagli i risultati di ricerca e
passi al sintetizzatore esattamente i dati ricevuti.
Lancio: python test_research_raw_api.py (oppure pytest).
"""

import asyncio
import json
import time
from dataclasses import dataclass, field

import research_backend as backend
import research_raw_api as raw


@dataclass
class Block:
    type: str
    text: str = ""
    id: str = ""
    name: str = ""
    input: dict = field(default_factory=dict)


@dataclass
class Response:
    content: list
    stop_reason: str
    usage: None = None


RECONCILIATION = "RECONCILIATION:\n- 2024 sales: contested (same period, different market scope)"


class FakeClient:
    def __init__(self):
        self.messages = self
        self.coordinator_turn = 0
        self.researcher_seen_results: list[dict] = []
        self.synthesizer_input = ""

    async def create(self, **kwargs):
        system = kwargs["system"]
        if system == backend.COORDINATOR_PROMPT:
            self.coordinator_turn += 1
            if self.coordinator_turn == 1:
                return Response([Block("tool_use", id=f"r{i}", name="delegate_research", input={"subtopic": s})
                                 for i, s in enumerate(backend.SUBTOPICS)], "tool_use")
            if self.coordinator_turn == 2:
                findings = json.dumps([m["content"] for m in kwargs["messages"][-1]["content"]])
                return Response([Block("tool_use", id="s1", name="delegate_synthesis", input={"reconciliation": RECONCILIATION, "findings": findings})], "tool_use")
            return Response([Block("text", text="done")], "end_turn")
        if system == backend.RESEARCHER_PROMPT:
            await asyncio.sleep(0.2)  # ogni ricercatore "lavora" 0.2 s
            last = kwargs["messages"][-1]["content"]
            if isinstance(last, str):
                subtopic = last.split(".")[0].removeprefix("Subtopic: ")
                return Response([Block("tool_use", id="w1", name="web_search", input={"query": f"heat pump {subtopic}"})], "tool_use")
            self.researcher_seen_results.append(json.loads(last[0]["content"]))
            return Response([Block("text", text='{"status": "ok"}')], "end_turn")
        self.synthesizer_input = kwargs["messages"][0]["content"]
        return Response([Block("text", text="## Key findings summary\n...")], "end_turn")


def test_delegations_in_the_same_response_run_in_parallel():
    client = FakeClient()
    start = time.monotonic()
    _, trace = asyncio.run(raw.run(client))
    elapsed = time.monotonic() - start
    assert trace["parallel_batches"] == [4]
    # Quattro ricercatori da 0.4 s ciascuno (due chiamate da 0.2 s): in
    # sequenza sarebbero 1.6 s.
    assert elapsed < 1.0


def test_search_results_are_trimmed_before_the_researcher_sees_them():
    client = FakeClient()
    asyncio.run(raw.run(client))
    for payload in client.researcher_seen_results:
        for result in payload.get("results", []) + payload.get("partial_results", []):
            assert set(result) == set(backend.RELEVANT_FIELDS)


def test_policy_researcher_sees_the_structured_timeout():
    client = FakeClient()
    asyncio.run(raw.run(client))
    assert any(p.get("failure_type") == "timeout" for p in client.researcher_seen_results)


def test_synthesizer_receives_exactly_what_the_coordinator_passed():
    client = FakeClient()
    _, trace = asyncio.run(raw.run(client))
    assert trace["synthesis_input"] in client.synthesizer_input


def test_coordinator_reconciliation_reaches_the_synthesizer():
    client = FakeClient()
    _, trace = asyncio.run(raw.run(client))
    assert trace["reconciliation"] == RECONCILIATION
    assert client.synthesizer_input.startswith(RECONCILIATION)


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
