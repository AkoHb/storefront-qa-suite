import pytest

from src.clients.storefront import StorefrontClient


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "malformed_auth",
    [
        "Bearer %7B%7D",
        "Barer %7B%7D",
        "Bearer ",
    ],
)
async def test_malformed_authorization_header_rejected_without_500(
    storefront: StorefrontClient,
    malformed_auth: str,
) -> None:
    resp = await storefront.get_order_raw(
        "ord_nonexistent_001",
        headers={"Authorization": malformed_auth, "X-Tenant-ID": "tenant_alpha"},
    )
    assert resp.status_code in {400, 401, 403, 404}


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "bad_quantity",
    [
        "1e5",
        "NaN",
        None,
        -1,
        True,
    ],
)
async def test_checkout_rejects_non_integer_or_negative_quantity(
    storefront: StorefrontClient,
    bad_quantity: object,
) -> None:
    resp = await storefront.request_raw(
        "POST",
        "/api/v1/checkout/sessions",
        json_body={"items": [{"sku_id": "sku_demo_001", "quantity": bad_quantity}]},
    )
    assert resp.status_code in {400, 409, 422}
