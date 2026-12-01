"""Test offline di support_backend.py: nessuna chiamata a Claude.

Fissano le garanzie che il task vuole mostrare: i controlli di policy
(prerequisito, soglia), gli errori strutturati, la normalizzazione delle
date. Lancio: python test_support_backend.py (oppure pytest).
"""

import support_backend as b


def verified_session(email: str = "mario.rossi@example.com") -> b.SupportSession:
    session = b.SupportSession()
    b.get_customer(session, email)
    return session


def test_order_operations_are_blocked_until_customer_is_verified():
    session = b.SupportSession()
    assert b.pre_tool_checks(session, "lookup_order", {"order_id": "ORD-1001"}) is not None
    assert b.pre_tool_checks(session, "search_customers", {"name": "Mario Rossi"}) is None
    b.get_customer(session, "mario.rossi@example.com")
    assert b.pre_tool_checks(session, "lookup_order", {"order_id": "ORD-1001"}) is None


def test_refund_above_threshold_is_blocked_and_points_to_escalation():
    session = verified_session("giulia.bianchi@example.com")
    reason = b.pre_tool_checks(session, "process_refund", {"order_id": "ORD-2002", "amount": "740.00", "reason": "x"})
    assert reason is not None and "escalate_to_human" in reason
    assert session.blocked_calls[-1]["tool"] == "process_refund"
    assert b.pre_tool_checks(session, "process_refund", {"order_id": "ORD-2003", "amount": "199.00", "reason": "x"}) is None


def test_unknown_email_is_a_valid_empty_result_not_an_error():
    payload, is_error = b.get_customer(b.SupportSession(), "nobody@example.com")
    assert payload == {"customer": None} and is_error is False


def test_name_search_can_return_several_matches_without_verifying():
    session = b.SupportSession()
    payload, _ = b.search_customers(session, "Luca Verdi")
    assert len(payload["matches"]) == 2
    assert session.verified_customer_id is None


def test_transient_error_is_retryable_and_then_succeeds():
    session = verified_session()
    first, is_error = b.lookup_order(session, "ORD-1003")
    assert is_error and first["errorCategory"] == "transient" and first["isRetryable"] is True
    second, is_error = b.lookup_order(session, "ORD-1003")
    assert not is_error and second["status"] == "in_transit"


def test_refund_outside_window_is_a_non_retryable_business_error_with_customer_message():
    payload, is_error = b.process_refund(verified_session(), "ORD-0999", "12.00", "cracked")
    assert is_error and payload["errorCategory"] == "business" and payload["isRetryable"] is False
    assert "refund window" in payload["customer_message"]


def test_refund_within_window_succeeds():
    session = verified_session()
    payload, is_error = b.process_refund(session, "ORD-1001", "89.90", "arrived broken")
    assert not is_error and payload["amount"] == "89.90"
    assert session.refunds == [{"order_id": "ORD-1001", "amount": "89.90", "reason": "arrived broken"}]


def test_backend_alone_does_not_enforce_the_prerequisite():
    # Senza il controllo fra modello e tool, un ordine si legge (e si
    # rimborsa) anche senza aver verificato nessuno: è il rischio della
    # sample question 1 della guida.
    session = b.SupportSession()
    payload, is_error = b.lookup_order(session, "ORD-1001")
    assert not is_error and payload["item"] == "Ceramic teapot"


def test_other_customers_orders_are_a_permission_error():
    payload, is_error = b.lookup_order(verified_session(), "ORD-2002")
    assert is_error and payload["errorCategory"] == "permission"


def test_dates_from_three_systems_become_iso():
    # legacy_oms scrive DD/MM/YYYY: "05/09/2026" è il 5 settembre, non il 9 maggio.
    order = {"delivered_at": "05/09/2026", "source_system": "legacy_oms"}
    assert b.normalize_dates(order)["delivered_at"] == "2026-09-05"
    assert b.normalize_dates({"delivered_at": "2026-09-20T10:00:00Z", "source_system": "web_store"})["delivered_at"] == "2026-09-20"
    assert b.normalize_dates({"customer": {"member_since": 1609459200}})["customer"]["member_since"] == "2021-01-01"
    assert b.normalize_dates({"eta": b.ORDERS["ORD-1003"]["eta"], "source_system": "legacy_oms"})["eta"] == "2026-10-03"


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
