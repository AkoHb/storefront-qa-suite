import hashlib
import hmac
import json
import uuid

from tests.contracts.storefront import WebhookDataPayload, WebhookPayload


def serialize_canonical_json(payload: WebhookPayload) -> bytes:
    return json.dumps(payload, separators=(",", ":")).encode("utf-8")


def sign_webhook_payload(payload_bytes: bytes, secret: str) -> str:
    digest = hmac.new(
        secret.encode("utf-8"),
        payload_bytes,
        hashlib.sha256,
    ).hexdigest()
    return f"sha256={digest}"


def build_webhook_headers(
    signature: str,
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    return {
        "Content-Type": "application/json",
        "X-Webhook-Signature": signature,
        **(extra or {}),
    }


def build_payment_webhook_payload(
    order_id: str,
    amount_cents: int,
    extra_data: WebhookDataPayload | None = None,
) -> WebhookPayload:
    data: WebhookDataPayload = {
        "order_id": order_id,
        "amount_cents": amount_cents,
        **(extra_data or {}),
    }
    return {
        "id": f"evt_{uuid.uuid4().hex}",
        "type": "payment_intent.succeeded",
        "data": data,
    }
