from typing import Literal, Protocol, TypedDict


class SkuRecord(TypedDict):
    id: str
    initial_stock: int
    price_cents: int


class SkuFactory(Protocol):
    async def __call__(
        self,
        *,
        initial_stock: int,
        price_cents: int,
    ) -> SkuRecord: ...


class CheckoutSessionResponse(TypedDict):
    order_id: str


class WebhookAckResponse(TypedDict, total=False):
    status: str


class PaymentTransactionRecord(TypedDict):
    id: str
    amount_cents: int


class OrderResponse(TypedDict):
    id: str
    status: str
    payment_transactions: list[PaymentTransactionRecord]


class InventoryResponse(TypedDict):
    sku_id: str
    available_quantity: int


class WebhookDataPayload(TypedDict, total=False):
    order_id: str
    amount_cents: int
    currency: str


class WebhookPayload(TypedDict):
    id: str
    type: str
    data: WebhookDataPayload

TenantRole = Literal["ORG_ADMIN", "BUYER", "VIEWER"]

class TenantActor(TypedDict):
    tenant_id: str
    user_id: str
    role: TenantRole
    bearer_token: str

