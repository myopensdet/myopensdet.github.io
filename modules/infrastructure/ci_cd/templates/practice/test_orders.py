# Template from myOpenSDET: https://myopensdet.github.io/
import os

import psycopg
import pytest
from shop.orders import SCHEMA, save_order

BOOK = {"sku": "SNS-0042", "price": 2499, "qty": 1}


@pytest.fixture
def conn():
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.fail("DATABASE_URL is not set")
    with psycopg.connect(url) as conn:
        conn.execute(SCHEMA)
        yield conn
        conn.rollback()  # every test leaves the table as it found it


def test_order_is_saved_with_its_total(conn):
    order_id = save_order(conn, [BOOK])
    row = conn.execute("SELECT sku, total_cents FROM orders WHERE id = %s", (order_id,)).fetchone()
    assert row == ("SNS-0042", 2499 + 499)


def test_database_refuses_a_negative_total(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO orders (sku, total_cents) VALUES ('SNS-0042', -1)")
