# Architectural Decision Records (ADRs)

## ADR-001: Migration to Web-First Next.js Frontend with FastAPI & MongoDB

- **Status**: Approved
- **Date**: 2026-08-22

### Context
The Bheem project was originally outlined with a Flutter mobile-first client and PostgreSQL database architecture. However, Bheem is fundamentally a data science, machine learning experiment tracking, and RAG workspace. Such applications require high information density, rich multi-pane dashboards, table visualizations, and desktop productivity workflows. Furthermore, MongoDB was selected as an explicit learning objective and primary data store.

### Decision
1. **Frontend**: Move from Flutter to a Next.js (App Router), React, TypeScript, and Tailwind CSS web application. The primary client target is desktop/web.
2. **Backend**: Maintain a decoupled Python FastAPI REST backend that handles all business, ML, and RAG logic.
3. **Database**: Use MongoDB as the primary application database instead of PostgreSQL.
4. **Vector Database**: Integrate Qdrant for RAG vector search in later phases.
5. **Future Mobile**: Mobile clients (Flutter or React Native) are deferred to future scope and will consume the same FastAPI endpoints without backend refactoring.

### Consequences
- Next.js becomes the primary frontend platform.
- MongoDB document storage handles project metadata, dataset catalog entries, experiment tracking, and chat histories.
- Frontend and backend reside in clean, separate top-level directories (`frontend/` and `backend/`).
- The backend remains frontend-independent.
