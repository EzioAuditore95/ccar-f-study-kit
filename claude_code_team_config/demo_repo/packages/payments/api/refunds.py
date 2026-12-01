"""Handler dei rimborsi del package payments.

Contiene di proposito un problema da far trovare al command `/review`:
l'importo del rimborso viene convertito in `float`, contro lo standard in
`docs/standards/money.md`.
"""

from decimal import Decimal

REFUND_LIMIT = Decimal("500.00")


async def issue_refund(order_id: str, amount: str) -> dict:
    """Emette un rimborso per un ordine, entro il limite automatico."""
    if not order_id.startswith("ORD-"):
        return {"error_category": "validation", "message": f"Invalid order id {order_id!r}."}

    value = float(amount)  # problema voluto: gli importi non sono mai float
    if value > REFUND_LIMIT:
        return {"error_category": "permission", "message": "Refund above the automatic limit."}

    return {"order_id": order_id, "refunded": value, "currency": "EUR"}
