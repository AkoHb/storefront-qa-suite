# storefront-qa-suite

Contract-driven asynchronous integration and E2E test automation framework for modern e-commerce storefronts. Built with strict static typing (`mypy --strict`, zero `Any`), `pytest-asyncio`, `httpx`, and automated CI quality gates.

## Architecture & Project Layout

```text
├── .github/workflows/
│   └── qa-pipeline.yml        # Ruff lint + Mypy strict typecheck + Pytest suite
├── src/
│   ├── clients/
│   │   ├── crypto.py          # Canonical JSON serialization & HMAC-SHA256 signing
│   │   └── storefront.py      # Typed async API client (checkout, orders, inventory, webhooks, RBAC)
│   ├── models/
│   │   └── storefront.py      # Strict TypedDict & Protocol API contracts (zero Any)
│   └── pages/                 # Page Object abstractions for E2E storefront flows
├── tests/
│   ├── api/
│   │   └── test_health_smoke.py
│   ├── e2e/
│   ├── helpers/
│   │   └── assertions.py      # Overloaded response & invariant assertion helpers
│   ├── integration/
│   │   ├── test_tenant_isolation_and_rbac.py
│   │   └── test_webhook_idempotency_and_inventory_sync.py
│   ├── unit/
│   │   └── test_webhook_crypto.py
│   └── conftest.py            # Async fixtures, tenant actors & automatic SKU teardown
└── pyproject.toml
```

## Test Coverage Matrix

| Layer | Module | Verified Invariants |
| :--- | :--- | :--- |
| **Unit** | `tests/unit/test_webhook_crypto.py` | Deterministic `HMAC-SHA256` signatures, tamper sensitivity, canonical JSON serialization |
| **Smoke** | `tests/api/test_health_smoke.py` | Immutable suite configuration & environment bootstrap |
| **Integration** | `tests/integration/test_webhook_idempotency_and_inventory_sync.py` | Payment webhook idempotency (`Idempotency-Key`), signature tampering rejection (`401/403`), concurrent last-item anti-oversell (`201` vs `409`) |
| **Security** | `tests/integration/test_tenant_isolation_and_rbac.py` | Cross-tenant IDOR isolation (`403/404` on foreign tenant orders) & RBAC catalog mutation enforcement (`VIEWER` -> `403`) |
| **Contract** | `tests/api/test_contract_validation.py` | Malformed `Authorization` headers (`%7B%7D`) & non-integer quantity edge cases (`"1e5"`, `"NaN"`, `None`, `bool`) |
| **E2E** | `tests/e2e/test_storefront_checkout_flow.py` | Page Object (`StorefrontPage`) DOM assertions & cart state transition via `Playwright` |


## Local Setup & Quality Gate

```bash
# Install dependencies and dev linters
python -m pip install --upgrade pip
pip install -e ".[dev]"

# 1. Lint & style checks
ruff check .

# 2. Strict static typecheck (zero Any)
mypy src tests

# 3. Run unit & contract tests
pytest -m "not integration and not e2e"

# 4. Run full integration suite against a live storefront environment
STOREFRONT_BASE_URL=http://127.0.0.1:8000 pytest -m integration
```
