"""Handler del catalogo prodotti."""

import re

SKU_PATTERN = re.compile(r"^CAT-\d{4}$")

PRODUCTS = {"CAT-0001": {"name": "Tazza", "price_cents": 1250, "currency": "EUR"}}


async def get_product(sku: str) -> dict:
    """Restituisce un prodotto del catalogo a partire dallo SKU."""
    if not SKU_PATTERN.match(sku):
        return {"error_category": "validation", "message": f"Invalid SKU {sku!r}."}
    product = PRODUCTS.get(sku)
    if product is None:
        return {"error_category": "not_found", "message": f"No product {sku!r}."}
    return {"sku": sku, **product}
