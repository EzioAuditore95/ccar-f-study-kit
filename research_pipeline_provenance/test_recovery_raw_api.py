"""Test offline del crash recovery (state_store.py, recovery_raw_api.py).

Il client finto fa delegare al coordinator TUTTI i sottotemi anche dopo la
ripartenza: è il caso peggiore, un modello che ignora le istruzioni sul
manifest. Il test verifica che il nostro codice non rifaccia comunque il
lavoro già salvato.

Lancio: python test_recovery_raw_api.py (oppure pytest).
"""

import asyncio
import json
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import recovery_raw_api as rec
import research_backend as backend
import state_store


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


class FakeClient:
    def __init__(self):
        self.messages = self
        self.researcher_runs: list[str] = []
        self.coordinator_systems: list[str] = []
        self.synthesizer_input = ""

    async def create(self, **kwargs):
        system = kwargs["system"]
        if system.startswith(backend.COORDINATOR_PROMPT):
            self.coordinator_systems.append(system)
            last = kwargs["messages"][-1]
            if len(kwargs["messages"]) == 1:
                return Response([Block("tool_use", id=f"r{i}", name="delegate_research", input={"subtopic": s})
                                 for i, s in enumerate(backend.SUBTOPICS)], "tool_use")
            if any(r.get("tool_use_id", "").startswith("r") for r in last["content"]):
                findings = json.dumps([r["content"] for r in last["content"]])
                return Response([Block("tool_use", id="s1", name="delegate_synthesis",
                                       input={"reconciliation": "RECONCILIATION: none", "findings": findings})], "tool_use")
            return Response([Block("text", text="done")], "end_turn")
        if system == backend.RESEARCHER_PROMPT:
            subtopic = kwargs["messages"][0]["content"].split(".")[0].removeprefix("Subtopic: ")
            self.researcher_runs.append(subtopic)
            result = {"subtopic": subtopic, "status": "ok", "findings": [{"claim": f"claim on {subtopic}"}], "error": None}
            return Response([Block("text", text=json.dumps(result))], "end_turn")
        self.synthesizer_input = kwargs["messages"][0]["content"]
        return Response([Block("text", text="## Key findings summary\n...")], "end_turn")


def crash_then_resume(crash_after: int):
    state_dir = Path(tempfile.mkdtemp())
    client = FakeClient()
    try:
        asyncio.run(rec.run_recoverable(client, state_dir, crash_after=crash_after))
        raise AssertionError("il crash simulato non è scattato")
    except rec.SimulatedCrash:
        pass
    runs_before = list(client.researcher_runs)
    trace = asyncio.run(rec.run_recoverable(client, state_dir))
    return state_dir, client, runs_before, trace


def test_manifest_lists_only_the_agents_that_finished_before_the_crash():
    state_dir, _, runs_before, _ = crash_then_resume(2)
    first_two = backend.SUBTOPICS[:2]
    assert runs_before == first_two
    manifest = json.loads((state_dir / state_store.MANIFEST).read_text())
    assert set(manifest["completed"]) >= set(first_two)


def test_resume_does_not_redo_saved_work_even_if_the_coordinator_asks():
    _, client, runs_before, trace = crash_then_resume(2)
    assert trace["resumed_with"] == backend.SUBTOPICS[:2]
    assert trace["reused"] == backend.SUBTOPICS[:2]
    assert trace["launched"] == backend.SUBTOPICS[2:]
    assert client.researcher_runs == runs_before + backend.SUBTOPICS[2:]


def test_resumed_coordinator_gets_the_manifest_in_its_prompt():
    _, client, _, _ = crash_then_resume(2)
    resumed_system = client.coordinator_systems[-1]
    assert "RESUMING AFTER A CRASH" in resumed_system
    assert "claim on sales trend in 2024" in resumed_system


def test_saved_results_reach_the_synthesizer():
    _, client, _, _ = crash_then_resume(2)
    for subtopic in backend.SUBTOPICS:
        assert f"claim on {subtopic}" in client.synthesizer_input


def test_parse_result_reads_json_inside_a_code_fence():
    text = 'Here it is:\n```json\n{"subtopic": "installation costs", "status": "ok"}\n```'
    assert state_store.parse_result(text)["subtopic"] == "installation costs"
    assert state_store.parse_result("no json here") is None


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
