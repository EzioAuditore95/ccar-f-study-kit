"""Test del package payments (vedi la regola .claude/rules/testing.md)."""

import asyncio

from packages.payments.api.refunds import issue_refund


def test_issue_refund_rejects_invalid_order_id():
    result = asyncio.run(issue_refund("4471", "10.00"))
    assert result["error_category"] == "validation"
