from playwright.async_api import Locator, Page, expect


class StorefrontPage:
    """Page Object encapsulating storefront UI selectors and user actions."""

    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")
        self.title: Locator = page.get_by_test_id("storefront-title")
        self.add_to_cart_button: Locator = page.get_by_test_id("add-to-cart")
        self.cart_counter: Locator = page.get_by_test_id("cart-count")

    async def open(self) -> None:
        await self._page.goto(f"{self._base_url}/", wait_until="domcontentloaded")
        await expect(self.title).to_have_text("Enterprise Storefront")

    async def add_single_item_to_cart(self) -> None:
        await expect(self.cart_counter).to_have_text("0")
        await self.add_to_cart_button.click()
        await expect(self.cart_counter).to_have_text("1")
