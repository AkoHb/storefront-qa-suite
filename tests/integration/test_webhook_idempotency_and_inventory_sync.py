import asyncio
import copy

import pytest

from src.clients.crypto import build_payment_webhook_payload
from src.clients.storefront import StorefrontClient
from src.models.storefront import SkuFactory, WebhookAckResponse


@pytest.mark.integration
@pytest.mark.asyncio
async def test_payment_webhook_idempotency_prevents_duplicate_fulfillment(
    storefront: StorefrontClient,
    webhook_secret: str,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=5, price_cents=12900)
    order_id = await storefront.create_checkout_order(sku["id"], quantity=2)

    webhook_body = build_payment_webhook_payload(order_id, 25800, {"currency": "USD"})
    idempotency_header = {"Idempotency-Key": webhook_body["id"]}

    first_resp = await storefront.send_signed_webhook(
        webhook_body,
        secret=webhook_secret,
        extra_headers=idempotency_header,
    )
    assert first_resp.status_code == 200

    duplicate_resp = await storefront.send_signed_webhook(
        webhook_body,
        secret=webhook_secret,
        extra_headers=idempotency_header,
    )
    assert duplicate_resp.status_code == 200
    ack_data: WebhookAckResponse = duplicate_resp.json()
    assert ack_data.get("status") in {"already_processed", "ok"}

    order = await storefront.get_order(order_id)
    assert order["status"] == "PAID"
    assert len(order["payment_transactions"]) == 1

    inventory = await storefront.get_inventory(sku["id"])
    assert inventory["available_quantity"] == 3


@pytest.mark.integration
@pytest.mark.asyncio
async def test_webhook_rejects_tampered_payload_signature(
    storefront: StorefrontClient,
    webhook_secret: str,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=3, price_cents=50000)
    order_id = await storefront.create_checkout_order(sku["id"], quantity=1)

    original_payload = build_payment_webhook_payload(order_id, 50000)
    tampered_payload = copy.deepcopy(original_payload)
    tampered_payload["data"]["amount_cents"] = 100

    resp = await storefront.send_signed_webhook(
        tampered_payload,
        secret=webhook_secret,
        signing_payload=original_payload,
    )
    assert resp.status_code in {401, 403}

    order = await storefront.get_order(order_id)
    assert order["status"] == "PENDING_PAYMENT"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_concurrent_checkout_prevents_last_item_oversell(
    storefront: StorefrontClient,
    seeded_sku_factory: SkuFactory,
) -> None:
    sku = await seeded_sku_factory(initial_stock=1, price_cents=9900)

    resp_a, resp_b = await asyncio.gather(
        storefront.post_raw_checkout(sku["id"], quantity=1),
        storefront.post_raw_checkout(sku["id"], quantity=1),
    )

    statuses = sorted([resp_a.status_code, resp_b.status_code])
    assert statuses == [201, 409], f"Expected, got {statuses}"

    inventory = await storefront.get_inventory(sku["id"])
    assert inventory["available_quantity"] == 0
