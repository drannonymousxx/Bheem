# Bheem — Testing Strategy

## Overview

Testing is integrated across both frontend and backend layers to maintain reliability.

## Backend Testing (FastAPI & ML Pipeline)

- **Framework**: `pytest` + `pytest-asyncio` + `httpx` (`AsyncClient`).
- **Database Isolation & Lifecycle**: Integration tests run against a real MongoDB instance (`mongo:7.0` container on port 27017) using an isolated test database (`bheem_test`). `test_db_client` is function-scoped to ensure each test function's `AsyncMongoClient` is created and closed on that test's event loop, resolving PyMongo 4.9+ cross-event-loop exceptions.
- **Verification Status**: 35 passed, 0 failed, 0 skipped.
  - `test_health.py` (2 tests: health check & MongoDB health check)
  - `test_projects.py` (9 tests: CRUD operations, validation, error handling)
  - `test_datasets.py` (11 tests: CSV/Parquet uploads, profiling, quality rating, path traversal security, file size enforcement)
  - `test_experiments.py` (13 tests: standalone ML models, preprocessor leakage prevention, classification/regression evaluators, reproducibility tolerances, model allowlist, cross-project rejection)

## Frontend Testing & Build Verification (Next.js 15)

- **Type Verification**: `npx tsc --noEmit` — 0 errors.
- **Production Build**: `npm run build` — Passed cleanly (utilizing `patch-readlink.js` Node hook to handle Windows external drive `readlink` EISDIR edge-cases for non-symlink paths).

