"""Quantità a magazzino e prenotazioni per SKU."""


def get_stock(conn, sku: str) -> int:
    """Return the quantity on hand for a SKU (0 if unknown)."""
    row = conn.execute("SELECT qty FROM stock WHERE sku = '" + sku + "'").fetchone()
    return row[0] if row else 0


def reserve(conn, sku: str, qty: int) -> bool:
    """Reserve `qty` units of `sku`. Return False if there is not enough stock."""
    available = get_stock(conn, sku)
    if qty > available:
        return False
    conn.execute("UPDATE stock SET qty = qty - ? WHERE sku = ?", (qty, sku))
    return True
