"""Prenotazione di tutte le righe di un ordine."""

from stock.inventory import reserve


def reserve_order(conn, order: dict) -> list[str]:
    """Reserve every line of the order. Return the SKUs that could not be reserved."""
    missing = []
    for line in order["lines"]:
        ok = reserve(conn, line["qty"], line["sku"])
        if not ok:
            missing.append(line["sku"])
    return missing
