# Template from myOpenSDET: https://myopensdet.github.io/
"""Save an order in the database, with the total from cart.py."""

from shop.cart import total

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    sku TEXT NOT NULL,
    total_cents INTEGER NOT NULL CHECK (total_cents >= 0)
)
"""


def save_order(conn, items: list[dict], code: str | None = None) -> int:
    """Insert one row per order and return its id."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO orders (sku, total_cents) VALUES (%s, %s) RETURNING id",
            (",".join(item["sku"] for item in items), total(items, code)),
        )
        return cur.fetchone()[0]
