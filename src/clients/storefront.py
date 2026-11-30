import httpx

from src.clients.crypto import (
    build_webhook_headers,
    serialize_canonical_json,
    sign_webhook_payload,
)
from src.models.storefront import (
    CheckoutSessionResponse,
    InventoryResponse,
    OrderResponse,
    WebhookPayload,
)


class StorefrontClient:
    def __init__(self, http_client: httpx.AsyncClient, api_prefix: str = "/api/v1") -> None:
        self._http = http_client
        self.api_prefix = api_prefix.rstrip("/")

    def get_checkout_url(self) -> str:
        return f"{self.api_prefix}/checkout/sessions"
    
    def get_payments_url(self) -> str:
        return f"{self.api_prefix}/webhooks/payments"
    
    def get_order_url(self, order_id: str) -> str:
        return f"{self.api_prefix}/orders/{order_id}"
    
    def get_inventory_url(self, sku_id: str) -> str:
        return f"{self.api_prefix}/inventory/{sku_id}"
    
    async def create_checkout_order(
        self,
        sku_id: str,
        quantity: int,
        *,
        headers: dict[str, str] | None = None,
    ) -> str:
        resp = await self._http.post(
            self.get_checkout_url(),
            json={"items": [{"sku_id": sku_id, "quantity": quantity}]},
            headers=headers,
        )
        assert resp.status_code == 201, f"Checkout creation failed: {resp.text}"
        session: CheckoutSessionResponse = resp.json()
        return session["order_id"]

    async def post_raw_checkout(
        self,
        sku_id: str,
        quantity: int,
        *,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return await self._http.post(
            self.get_checkout_url(),
            json={"items": [{"sku_id": sku_id, "quantity": quantity}]},
            headers=headers,
        )

    async def send_signed_webhook(
        self,
        payload: WebhookPayload,
        *,
        secret: str,
        signing_payload: WebhookPayload | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        raw_body = serialize_canonical_json(payload)
        raw_to_sign = serialize_canonical_json(signing_payload or payload)
        signature = sign_webhook_payload(raw_to_sign, secret)
        headers = build_webhook_headers(signature, extra_headers)
        return await self._http.post(
            self.get_payments_url(),
            content=raw_body,
            headers=headers,
        )

    async def get_order(
        self,
        order_id: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> OrderResponse:
        resp = await self._http.get(self.get_order_url(order_id), headers=headers)
        assert resp.status_code == 200, f"Order fetch failed: {resp.text}"
        order: OrderResponse = resp.json()
        return order

    async def get_order_raw(
        self,
        order_id: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return await self._http.get(self.get_order_url(order_id), headers=headers)

    async def get_inventory(
        self,
        sku_id: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> InventoryResponse:
        resp = await self._http.get(self.get_order_url(sku_id), headers=headers)
        assert resp.status_code == 200, f"Inventory fetch failed: {resp.text}"
        inventory: InventoryResponse = resp.json()
        return inventory

    async def request_raw(
        self,
        method: str,
        endpoint: str,
        *,
        json_body: dict[str, object] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return await self._http.request(
            method,
            endpoint,
            json=json_body,
            headers=headers,
        )
