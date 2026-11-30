import pytest

from src.clients.storefront import StorefrontClient
from src.models.storefront import SkuFactory, TenantActor


def auth_headers(actor: TenantActor) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {actor['bearer_token']}",
        "X-Tenant-ID": actor["tenant_id"],
    }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_cross_tenant_order_access_is_blocked_against_idor(
    storefront: StorefrontClient,
    seeded_sku_factory: SkuFactory,
    tenant_alpha_admin: TenantActor,
    tenant_beta_admin: TenantActor,
) -> None:
    sku = await seeded_sku_factory(initial_stock=10, price_cents=15000)
    alpha_headers = auth_headers(tenant_alpha_admin)
    beta_headers = auth_headers(tenant_beta_admin)

    alpha_order_id = await storefront.create_checkout_order(
        sku["id"],
        quantity=1,
        headers=alpha_headers,
    )

    leak_resp = await storefront.get_order_raw(alpha_order_id, headers=beta_headers)
    assert leak_resp.status_code in {403, 404}

    owner_order = await storefront.get_order(alpha_order_id, headers=alpha_headers)
    assert owner_order["id"] == alpha_order_id


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("method", "endpoint"),
    [
        ("POST", "/api/v1/admin/skus"),
        ("DELETE", "/api/v1/admin/skus/sku_protected_001"),
    ],
)
async def test_rbac_denies_privileged_catalog_mutations_for_viewer_role(
    storefront: StorefrontClient,
    tenant_alpha_viewer: TenantActor,
    method: str,
    endpoint: str,
) -> None:
    resp = await storefront.request_raw(
        method,
        endpoint,
        json_body={"code": "SKU-UNAUTH", "initial_stock": 1, "price_cents": 1000},
        headers=auth_headers(tenant_alpha_viewer),
    )
    assert resp.status_code == 403
