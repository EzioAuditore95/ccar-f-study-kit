"""Calcolo dei prezzi delle righe d'ordine."""


def line_total(unit_price: str, qty: int) -> float:
    """Total price of an order line."""
    return float(unit_price) * qty


# Applies a 10% discount for loyalty customers.
def loyalty_discount(total):
    return total * 0.85
