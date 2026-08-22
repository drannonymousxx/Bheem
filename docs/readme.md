# Bheem — AI & Data Science Workspace

Bheem is a modern, desktop-first web application designed for data exploration, machine learning experiment tracking, and Retrieval-Augmented Generation (RAG).

## Architecture Summary

- **Frontend**: Next.js (App Router), React, TypeScript, Tailwind CSS
- **Backend**: Python 3.11+, FastAPI, Pydantic (REST API)
- **Primary Database**: MongoDB (Application metadata, project state, datasets, experiments)
- **Vector Database**: Qdrant (Introduced during RAG phases)
- **Object Storage**: Local file system initially (S3-compatible later)
- **AI / ML**: Python ecosystem (Pandas, Polars, Scikit-Learn, XGBoost, LightGBM, SHAP, Hugging Face)

## Repository Structure

```
Bheem/
├── docs/                      # Architectural & design documentation
│   ├── readme.md
│   ├── mastercontext.md
│   ├── productspec.md
│   ├── architecture.md
│   ├── techstack.md
│   ├── userflow.md
│   ├── database.md
│   ├── api.md
│   ├── frontend.md
│   ├── backend.md
│   ├── datapipeline.md
│   ├── mlpipeline.md
│   ├── rag.md
│   ├── ragevaluation.md
│   ├── modeltraining.md
│   ├── experients.md
│   ├── development.md
│   ├── security.md
│   ├── testing.md
│   ├── deployment.md
│   ├── futuremobiledeployment.md
│   ├── desicions.md
│   └── chanellog.md
```

## Documentation Index

- [Master Context](file:///d:/Projects/Bheem/docs/mastercontext.md) — High-level goals, philosophy, and phase breakdown.
- [Product Specification](file:///d:/Projects/Bheem/docs/productspec.md) — Screen breakdown and functional requirements.
- [System Architecture](file:///d:/Projects/Bheem/docs/architecture.md) — End-to-end component topology and boundaries.
- [Technology Stack](file:///d:/Projects/Bheem/docs/techstack.md) — Tooling, libraries, and frameworks.
- [Database Architecture](file:///d:/Projects/Bheem/docs/database.md) — MongoDB collection schemas and storage rules.
- [API Specification](file:///d:/Projects/Bheem/docs/api.md) — REST API endpoints and payload schemas.
- [Frontend Architecture](file:///d:/Projects/Bheem/docs/frontend.md) — Next.js layout, components, and state management.
- [Backend Architecture](file:///d:/Projects/Bheem/docs/backend.md) — FastAPI service layer design and domain isolation.
- [Development Guide](file:///d:/Projects/Bheem/docs/development.md) — Local setup and development workflows.
- [Architectural Decisions](file:///d:/Projects/Bheem/docs/desicions.md) — ADRs tracking major architecture choices.
- [Changelog](file:///d:/Projects/Bheem/docs/chanellog.md) — Project revision history.

## Development Phases

1. **Phase 1**: Next.js Frontend Foundation & UI Shell
2. **Phase 2**: FastAPI Backend Core & MongoDB Integration
3. **Phase 3**: Dataset Management & Data Profiling Pipeline
4. **Phase 4**: Machine Learning Foundation & Experiment Tracking
5. **Phase 5**: Knowledge Base Indexing & Vector Search (Qdrant)
6. **Phase 6**: RAG Pipeline, Reranking & Evaluation
7. **Phase 7**: Fine-tuning & Advanced ML Workflows
