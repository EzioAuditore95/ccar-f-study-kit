"""Test del catalogo (vedi la regola .claude/rules/testing.md)."""

import asyncio

from packages.catalog.api.products import get_product


def test_get_product_rejects_lowercase_sku():
    result = asyncio.run(get_product("cat-0001"))
    assert result["error_category"] == "validation"
