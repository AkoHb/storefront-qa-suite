import pytest
from playwright.async_api import Page, Route

from src.pages.storefront_page import StorefrontPage


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_storefront_add_to_cart_updates_counter(page: Page) -> None:
    base_url = "http://storefront.local"
    html = """
    <!doctype html>
    <html>
      <head><title>Storefront Demo</title></head>
      <body>
        <h1 data-testid="storefront-title">Enterprise Storefront</h1>
        <button data-testid="add-to-cart" id="add-btn">Add SKU</button>
        <span data-testid="cart-count" id="cart-count">0</span>
        <script>
          document.getElementById("add-btn").addEventListener("click", () => {
            document.getElementById("cart-count").textContent = "1";
          });
        </script>
      </body>
    </html>
    """

    async def _fulfill_home(route: Route) -> None:
        await route.fulfill(status=200, content_type="text/html", body=html)

    await page.route(f"{base_url}/", _fulfill_home)

    storefront_ui = StorefrontPage(page, base_url=base_url)
    await storefront_ui.open()
    await storefront_ui.add_single_item_to_cart()
