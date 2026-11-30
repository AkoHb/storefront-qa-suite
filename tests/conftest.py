import os
import uuid
from collections.abc import AsyncIterator

import httpx
import pytest

from src.clients.storefront import StorefrontClient
from src.models.storefront import SkuFactory, SkuRecord


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("STOREFRONT_BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session")
def webhook_secret() -> str:
    return os.getenv("STOREFRONT_WEBHOOK_SECRET", "whsec_test_local_secret_key_2026")


@pytest.fixture
async def api_client(base_url: str) -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(
        base_url=base_url,
        timeout=httpx.Timeout(10.0, connect=3.0),
    ) as client:
        yield client


@pytest.fixture
def storefront(api_client: httpx.AsyncClient) -> StorefrontClient:
    return StorefrontClient(api_client)


@pytest.fixture
async def seeded_sku_factory(
    api_client: httpx.AsyncClient,
) -> AsyncIterator[SkuFactory]:
    created_sku_ids: list[str] = []

    async def _create_sku(
        *,
        initial_stock: int,
        price_cents: int,
    ) -> SkuRecord:
        sku_code = f"SKU-{uuid.uuid4().hex[:8].upper()}"
        resp = await api_client.post(
            "/api/v1/admin/skus",
            json={
                "code": sku_code,
                "initial_stock": initial_stock,
                "price_cents": price_cents,
            },
        )
        assert resp.status_code == 201, f"Failed to seed SKU: {resp.text}"
        record: SkuRecord = resp.json()
        created_sku_ids.append(record["id"])
        return record

    yield _create_sku

    for sku_id in reversed(created_sku_ids):
        await api_client.delete(f"/api/v1/admin/skus/{sku_id}")
