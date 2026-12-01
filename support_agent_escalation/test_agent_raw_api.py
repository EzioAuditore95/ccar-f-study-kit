"""Test offline del ciclo di agent_raw_api.py, con un client finto.

Il client restituisce risposte PROGRAMMATE (le tool call che un modello
potrebbe fare), quindi il test non verifica le scelte del modello: verifica
che il NOSTRO ciclo agganci i controlli nel punto giusto. È la parte che,
nell'SDK, fa il motore con gli hook.

Stesso approccio del client mockato di multi_agent_orchestration_parallel/.
Lancio: python test_agent_raw_api.py (oppure pytest).
"""

import json
from dataclasses import dataclass, field

import agent_raw_api as agent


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


def call(tool_id: str, name: str, **tool_input) -> Response:
    return Response([Block("tool_use", id=tool_id, name=name, input=tool_input)], "tool_use")


def final(text: str) -> Response:
    return Response([Block("text", text=text)], "end_turn")


class FakeClient:
    """Restituisce le risposte in ordine e ricorda cosa ha ricevuto."""

    def __init__(self, responses: list[Response]):
        self.responses = list(responses)
        self.received = []
        self.systems = []
        self.messages = self

    def create(self, **kwargs):
        self.received.append(json.loads(json.dumps(kwargs["messages"], default=lambda o: o.__dict__)))
        self.systems.append(kwargs["system"])
        return self.responses.pop(0)


def last_tool_result(client: FakeClient) -> dict:
    return client.received[-1][-1]["content"][0]


def test_refund_above_threshold_never_executes_and_model_is_told_to_escalate():
    client = FakeClient([
        call("t1", "get_customer", email="giulia.bianchi@example.com"),
        call("t2", "process_refund", order_id="ORD-2002", amount="740.00", reason="dead pixels"),
        final("Escalated."),
    ])
    session, calls, _ = agent.run_scenario(client, "threshold")
    blocked = last_tool_result(client)
    assert blocked["is_error"] is True and "escalate_to_human" in blocked["content"]
    assert session.refunds == []
    assert calls == ["get_customer", "process_refund"]


def test_without_controls_the_same_refund_goes_through():
    client = FakeClient([
        call("t1", "get_customer", email="giulia.bianchi@example.com"),
        call("t2", "process_refund", order_id="ORD-2002", amount="740.00", reason="dead pixels"),
        final("Refunded."),
    ])
    session, _, _ = agent.run_scenario(client, "threshold", with_hooks=False)
    assert session.refunds[0]["amount"] == "740.00"


def test_second_customer_message_arrives_with_the_whole_conversation():
    # CONCETTO 7bis (CONCETTI.md): l'API è senza stato. Quando il cliente
    # ribadisce la richiesta, il modello deve ricevere anche il primo
    # messaggio e la risposta dell'agente, altrimenti non sa che è la
    # seconda volta.
    client = FakeClient([
        final("I'm sorry about the teapot. I can refund it right now: shall I?"),
        call("e1", "escalate_to_human", customer_id=None, reason_category="customer_request",
             summary="Customer asked twice for a human.", root_cause="Customer preference.",
             amount=None, recommended_action="Call the customer back."),
        final("I'm passing you to a colleague."),
    ])
    session, calls, _ = agent.run_scenario(client, "frustrated")
    second_turn = client.received[1]
    assert [m["role"] for m in second_turn] == ["user", "assistant", "user"]
    assert "shall I?" in second_turn[1]["content"]
    assert calls == ["escalate_to_human"] and len(session.escalations) == 1


def test_case_facts_from_tool_results_are_in_every_later_request():
    # CONCETTO 7ter (CONCETTI.md): i fatti li estrae il codice dai risultati
    # dei tool, e il secondo messaggio del cliente li riceve nel system prompt
    # anche se la risposta dell'agente non li ripeteva.
    client = FakeClient([
        call("t1", "get_customer", email="mario.rossi@example.com"),
        call("t2", "lookup_order", order_id="ORD-1001"),
        final("I'm sorry. I can help with that teapot."),
        final("Of course, one moment."),
    ])
    agent.run_scenario(client, "frustrated")
    last_system = client.systems[-1]
    assert "ORD-1001: item Ceramic teapot, amount 89.90" in last_system
    assert "delivered_at 2026-09-05" in last_system and "today, for every policy calculation: 2026-09-30" in last_system
    assert "ORD-1001" not in client.systems[0]


def test_order_lookup_before_verification_is_blocked():
    client = FakeClient([call("t1", "lookup_order", order_id="ORD-3005"), final("Please send your email.")])
    session, _, _ = agent.run_scenario(client, "ambiguous")
    assert last_tool_result(client)["is_error"] is True
    assert session.blocked_calls[0]["tool"] == "lookup_order"


def test_dates_are_normalized_before_the_model_sees_them():
    client = FakeClient([
        call("t1", "get_customer", email="mario.rossi@example.com"),
        call("t2", "lookup_order", order_id="ORD-1001"),
        final("Done."),
    ])
    agent.run_scenario(client, "damaged")
    seen = json.loads(last_tool_result(client)["content"])
    assert seen["delivered_at"] == "2026-09-05"


def test_transient_error_reaches_the_model_as_retryable():
    client = FakeClient([
        call("t1", "get_customer", email="mario.rossi@example.com"),
        call("t2", "lookup_order", order_id="ORD-1003"),
        final("Retrying later."),
    ])
    agent.run_scenario(client, "multi")
    result = last_tool_result(client)
    assert result["is_error"] is True and json.loads(result["content"])["isRetryable"] is True


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
