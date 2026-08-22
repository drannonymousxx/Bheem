# Bheem — System Architecture

## Architecture Overview

Bheem follows a clean, decoupled architecture separating the presentation layer, API service layer, domain engines, and infrastructure stores.

```
┌─────────────────────────────────────────────────────────────┐
│                    Clients (Presentation)                   │
├──────────────────────────────┬──────────────────────────────┤
│  Next.js (Web/Desktop First) │  Future Mobile (Flutter/RN) │
│  React + TS + Tailwind       │  (Separate future client)    │
└──────────────┬───────────────┴──────────────┬───────────────┘
               │                              │
               └──────────────┬───────────────┘
                              │ HTTP / REST API
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                         │
├─────────────────────────────────────────────────────────────┤
│  API Routes        (/api/v1/* handlers)                     │
│  Service Layer     (Business logic & workflows)             │
│  Domain Layer      (ML Pipeline, RAG Engine, Profiler)      │
│  Infrastructure    (Database connectors, File Storage)      │
└──────────────┬──────────────┬───────────────┬───────────────┘
               │              │               │
      ┌────────┴───────┐ ┌────┴────────┐ ┌────┴────────┐
      ▼                ▼ ▼             ▼ ▼             ▼
┌───────────┐    ┌───────────┐   ┌───────────┐   ┌───────────┐
│  MongoDB  │    │  Local /  │   │  Qdrant   │   │  Async    │
│ (App DB)  │    │  S3 Files │   │(Vector DB)│   │  Workers  │
└───────────┘    └───────────┘   └───────────┘   └───────────┘
```

## Component Boundaries

### 1. Presentation Layer (Next.js)
- Responsible exclusively for user interface rendering, client state, and interactive controls.
- Communicates with backend via standardized Axios/Fetch API client.
- No direct database access or heavy data crunching.

### 2. Service & REST Layer (FastAPI)
- Exposes versioned endpoints (`/api/v1/`).
- Validates request and response payloads using Pydantic schemas.
- Route handlers remain thin; all core logic delegates to application service components.

### 3. Application Services & Domain Engines
- **Data Engine**: Dataset parsing, cleaning, feature profiling (Pandas/Polars).
- **ML Engine**: Scikit-Learn, XGBoost, LightGBM training, metric computation, SHAP evaluation.
- **RAG Engine**: Document loading, text chunking, embedding generation, Qdrant vector retrieval, hybrid reranking, LLM orchestration.

### 4. Infrastructure & Data Stores
- **MongoDB**: Primary application database storing users, project metadata, dataset records, experiment runs, chat sessions, and evaluations.
- **Object / File Storage**: Physical filesystem (local in dev, S3 later) storing raw CSVs, uploaded PDFs, binary model models (.pkl/.json), and exports.
- **Qdrant**: High-performance vector database storing document chunks and embeddings (introduced during RAG phase).

## Decoupled Backend Guarantee

The FastAPI backend is strictly frontend-agnostic. Route responses deliver pure JSON payloads adhering to OpenAPI specifications, enabling future client applications (such as a Flutter or React Native mobile app) to reuse 100% of the backend services without modification.