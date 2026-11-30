import httpx

from tests.contracts.storefront import (
    CheckoutSessionResponse,
    OrderResponse,
    WebhookPayload,
)
from tests.helpers.assertions import verify_json_response
from tests.helpers.crypto import serialize_canonical_json


async def create_checkout_order(
    api_client: httpx.AsyncClient,
    sku_id: str,
    quantity: int,
) -> str:
    resp = await api_client.post(
        "/api/v1/checkout/sessions",
        json={"items": [{"sku_id": sku_id, "quantity": quantity}]},
    )
    assert resp.status_code == 201
    session: CheckoutSessionResponse = resp.json()
    return session["order_id"]


async def post_payment_webhook(
    api_client: httpx.AsyncClient,
    payload: WebhookPayload,
    headers: dict[str, str],
) -> httpx.Response:
    return await api_client.post(
        "/api/v1/webhooks/payments",
        content=serialize_canonical_json(payload),
        headers=headers,
    )


async def fetch_and_check_order(
    api_client: httpx.AsyncClient,
    order_id: str,
    expected_status: str,
) -> OrderResponse:
    order_resp = await api_client.get(f"/api/v1/orders/{order_id}")
    assert order_resp.status_code == 200
    order: OrderResponse = order_resp.json()
    assert order["status"] == expected_status
    return order


async def assert_inventory_quantity(
    api_client: httpx.AsyncClient,
    sku_id: str,
    expected_qty: int,
) -> None:
    stock_resp = await api_client.get(f"/api/v1/inventory/{sku_id}")
    verify_json_response(stock_resp, "available_quantity", expected_qty)
