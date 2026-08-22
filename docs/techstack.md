# Bheem — Technology Stack

## Frontend (Web Application)

- **Framework**: Next.js (App Router)
- **Language**: TypeScript
- **UI Library**: React 18+
- **Styling**: Tailwind CSS, Lucide Icons, Framer Motion (for dynamic micro-animations)
- **State & Data Fetching**: React Hooks, TanStack Query (React Query) / Axios
- **Form & Validation**: React Hook Form, Zod

## Backend (REST API)

- **Language**: Python 3.11+
- **Web Framework**: FastAPI
- **Data Validation & Settings**: Pydantic v2, Pydantic-Settings
- **Server**: Uvicorn / Gunicorn
- **Security & Auth**: PyJWT, Passlib (Argon2 / Bcrypt)

## Database & Vector Storage

- **Primary Application Database**: MongoDB
  - Driver: Motor (Async Python Driver) / PyMongo
- **Vector Database**: Qdrant (Phase 5+)
  - Driver: `qdrant-client`
- **File & Artifact Storage**: Local Filesystem (Dev) / S3 Compatible (Prod)

## Data Science & Machine Learning

- **Data Processing**: Pandas, NumPy, Polars
- **Machine Learning**: Scikit-Learn, XGBoost, LightGBM
- **Explainability**: SHAP
- **Deep Learning & Embeddings**: PyTorch, Hugging Face Transformers, Sentence-Transformers
- **Experiment Tracking**: Custom MongoDB logger + Optuna (Phase 4+)

## RAG & Search (Phases 5-6)

- **Hybrid Search**: BM25 (rank_bm25) + Dense Vector Search (Qdrant)
- **Reranking**: SentenceTransformers Cross-Encoder
- **Evaluation**: RAGAS / Custom Metrics Pipeline
