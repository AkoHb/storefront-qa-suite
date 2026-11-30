import asyncio
import copy

import httpx
import pytest

from tests.contracts.storefront import SkuFactory, WebhookAckResponse
from tests.helpers.crypto import (
    build_payment_webhook_payload,
    build_webhook_headers,
    serialize_canonical_json,
    sign_webhook_payload,
)
from tests.helpers.storefront_client import (
    assert_inventory_quantity,
    create_checkout_order,
    fetch_and_check_order,
    post_payment_webhook,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_payment_webhook_idempotency_prevents_duplicate_fulfillment(
    api_client: httpx.AsyncClient,
    webhook_secret: str,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=5, price_cents=12900)
    order_id = await create_checkout_order(api_client, sku["id"], quantity=2)

    webhook_body = build_payment_webhook_payload(order_id, 25800, {"currency": "USD"})
    signature = sign_webhook_payload(serialize_canonical_json(webhook_body), webhook_secret)
    headers = build_webhook_headers(signature, {"Idempotency-Key": webhook_body["id"]})

    first_resp = await post_payment_webhook(api_client, webhook_body, headers)
    assert first_resp.status_code == 200

    duplicate_resp = await post_payment_webhook(api_client, webhook_body, headers)
    assert duplicate_resp.status_code == 200
    ack_data: WebhookAckResponse = duplicate_resp.json()
    assert ack_data.get("status") in {"already_processed", "ok"}

    order = await fetch_and_check_order(api_client, order_id, expected_status="PAID")
    assert len(order["payment_transactions"]) == 1

    await assert_inventory_quantity(api_client, sku["id"], expected_qty=3)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_webhook_rejects_tampered_payload_signature(
    api_client: httpx.AsyncClient,
    webhook_secret: str,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=3, price_cents=50000)
    order_id = await create_checkout_order(api_client, sku["id"], quantity=1)

    original_payload = build_payment_webhook_payload(order_id, 50000)
    signature = sign_webhook_payload(serialize_canonical_json(original_payload), webhook_secret)
    headers = build_webhook_headers(signature)

    tampered_payload = copy.deepcopy(original_payload)
    tampered_payload["data"]["amount_cents"] = 100

    resp = await post_payment_webhook(api_client, tampered_payload, headers)
    assert resp.status_code in {401, 403}

    await fetch_and_check_order(api_client, order_id, expected_status="PENDING_PAYMENT")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_concurrent_checkout_prevents_last_item_oversell(
    api_client: httpx.AsyncClient,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=1, price_cents=9900)
    payload = {"items": [{"sku_id": sku["id"], "quantity": 1}]}

    resp_a, resp_b = await asyncio.gather(
        api_client.post("/api/v1/checkout/sessions", json=payload),
        api_client.post("/api/v1/checkout/sessions", json=payload),
    )

    statuses = sorted([resp_a.status_code, resp_b.status_code])
    assert statuses == [201, 409], f"Expected, got {statuses}"

    await assert_inventory_quantity(api_client, sku["id"], expected_qty=0)
