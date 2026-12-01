"""Report giornaliero del magazzino."""


def daily_report(conn):
    x = conn.execute("SELECT sku, qty FROM stock ORDER BY sku").fetchall()
    for r in x:
        print(f"{r[0]}: {r[1]} units on hand as of the end of the business day, including reserved units")
    return len(x)
