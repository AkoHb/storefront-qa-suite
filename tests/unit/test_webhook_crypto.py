import json

import pytest

from tests.helpers.crypto import (
    build_payment_webhook_payload,
    build_webhook_headers,
    serialize_canonical_json,
    sign_webhook_payload,
)


def test_serialize_canonical_json_strips_whitespace() -> None:
    payload = build_payment_webhook_payload("ord_1001", 25800, {"currency": "USD"})
    raw = serialize_canonical_json(payload)
    decoded = raw.decode("utf-8")

    assert " " not in decoded
    assert json.loads(decoded) == payload


def test_sign_webhook_payload_is_deterministic_and_sensitive_to_tampering() -> None:
    secret = "whsec_unit_test_secret_key"
    payload = build_payment_webhook_payload("ord_2002", 50000)
    raw = serialize_canonical_json(payload)

    sig_first = sign_webhook_payload(raw, secret)
    sig_second = sign_webhook_payload(raw, secret)

    assert sig_first.startswith("sha256=")
    assert len(sig_first) == len("sha256=") + 64
    assert sig_first == sig_second

    tampered_raw = raw.replace(b"50000", b"100")
    assert sign_webhook_payload(tampered_raw, secret) != sig_first
    assert sign_webhook_payload(raw, "wrong_secret") != sig_first


@pytest.mark.parametrize(
    ("extra_headers", "expected_key", "expected_val"),
    [
        (None, "Content-Type", "application/json"),
        ({"Idempotency-Key": "evt_abc123"}, "Idempotency-Key", "evt_abc123"),
    ],
)
def test_build_webhook_headers_merges_optional_metadata(
    extra_headers: dict[str, str] | None,
    expected_key: str,
    expected_val: str,
) -> None:
    headers = build_webhook_headers("sha256=deadbeef", extra_headers)

    assert headers["X-Webhook-Signature"] == "sha256=deadbeef"
    assert headers[expected_key] == expected_val
