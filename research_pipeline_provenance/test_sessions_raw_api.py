"""Test offline di sessions_raw_api.py: ripresa e fork come operazioni su
file, con un client finto che ricorda cosa ha ricevuto.

Lancio: python test_sessions_raw_api.py (oppure pytest).
"""

import tempfile
from dataclasses import dataclass
from pathlib import Path

import sessions_raw_api as sessions


@dataclass
class Block:
    type: str
    text: str = ""

    def model_dump(self):
        return {"type": self.type, "text": self.text}


@dataclass
class Response:
    content: list
    stop_reason: str = "end_turn"


class FakeClient:
    def __init__(self):
        self.messages = self
        self.last_messages = []

    def create(self, **kwargs):
        self.last_messages = list(kwargs["messages"])
        return Response([Block("text", f"reply to: {kwargs['messages'][-1]['content']}")])


def with_temp_dir(test):
    def wrapper():
        with tempfile.TemporaryDirectory() as tmp:
            sessions.SESSIONS_DIR = Path(tmp)
            test()
    return wrapper


@with_temp_dir
def test_resume_sends_the_whole_previous_conversation():
    client = FakeClient()
    sid, _, _ = sessions.turn(client, None, "first question")
    sessions.turn(client, sid, "second question")
    sent = [m["content"] for m in client.last_messages if m["role"] == "user"]
    assert sent == ["first question", "second question"]


@with_temp_dir
def test_fork_starts_from_the_same_history_and_then_diverges():
    client = FakeClient()
    base, _, _ = sessions.turn(client, None, "shared analysis")
    a, b = sessions.fork(base), sessions.fork(base)
    assert len({base, a, b}) == 3
    sessions.turn(client, a, "codeword ALPHA")
    sessions.turn(client, b, "any codeword?")
    seen_by_b = [m["content"] for m in client.last_messages if m["role"] == "user"]
    assert seen_by_b == ["shared analysis", "any codeword?"]
    assert len(sessions.load(base)) == 2  # la base non è stata toccata dai fork


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
