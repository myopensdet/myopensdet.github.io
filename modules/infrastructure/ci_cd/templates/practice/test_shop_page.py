# Template from myOpenSDET: https://myopensdet.github.io/
from pathlib import Path

from playwright.sync_api import Page, expect

PAGE = (Path(__file__).parents[1] / "web" / "index.html").as_uri()


def test_page_has_a_title(page: Page):
    page.goto(PAGE)
    expect(page.get_by_role("heading", name="Practice shop")).to_be_visible()


def test_add_to_cart_counts_items(page: Page):
    page.goto(PAGE)
    page.get_by_role("button", name="Add to cart").click()
    expect(page.locator("#cart")).to_have_text("Cart: 1 item")
    page.get_by_role("button", name="Add to cart").click()
    expect(page.locator("#cart")).to_have_text("Cart: 2 items")
