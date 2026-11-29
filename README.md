# Storefront QA Suite

[![QA Pipeline](https://github.com<YOUR_GITHUB_USERNAME>/storefront-qa-suite/actions/workflows/qa-pipeline.yml/badge.svg)](https://github.com<YOUR_GITHUB_USERNAME>/storefront-qa-suite/actions/workflows/qa-pipeline.yml)
![Python](https://shields.io)
![Pytest](https://shields.io)
![Playwright](https://shields.io)

End-to-end and API test automation framework focused on storefront reliability, cart concurrency, and checkout critical paths.

## Architecture & Tech Stack

- **Test Runner:** `Pytest` + `pytest-asyncio` (strict mode) + `pytest-xdist` for parallel execution
- **API & Contract Layer:** `HTTPX` (`AsyncClient`) + `Pydantic v2` for strict response schema validation
- **UI / E2E Layer:** `Playwright` (Python) with Page Object Model (`POM`) and reusable `storage_state` authentication
- **Data Integrity:** `SQLAlchemy` / `psycopg` fixtures for state verification and test data isolation
- **Code Quality & CI:** `Ruff` linter/formatter + automated execution on every push via `GitHub Actions`

## Key Test Coverage

- **Critical Checkout Path (E2E):** Product search, cart state persistence, discount application, and order confirmation flow.
- **Cart Idempotency & Race Conditions (API):** Concurrent `DELETE` and quantity update requests (`asyncio.gather`) to ensure duplicate clicks and network retries never corrupt cart state or trigger `5xx` errors.
- **Session & Auth Resilience (API):** Multiple login attempts handling, expired token rejection, and strict payload validation.

## Quick Start

```bash
# 1. Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. Install Playwright Chromium browser
playwright install chromium

# 3. Run linter and full test suite
ruff check .
pytest -v
```
