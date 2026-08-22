# Bheem — Testing Strategy

## Overview

Testing is integrated across both frontend and backend layers to maintain reliability.

## Backend Testing (FastAPI)

- **Framework**: `pytest` + `pytest-asyncio` + `httpx`.
- **API Tests**: Test REST endpoints using FastAPI's AsyncTestClient.
- **Database Isolation**: Tests execute against an isolated test database (e.g. `bheem_test_db`) or mocked MongoDB motor collections.

## Frontend Testing (Next.js)

- **Unit & Component Testing**: React Testing Library + Jest / Vitest for UI component rendering and hook testing.
- **End-to-End Testing**: Playwright / Cypress for verifying user flows (auth, project creation, dataset navigation).
