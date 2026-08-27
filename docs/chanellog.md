## [0.7.0] - 2026-08-27

### Phase 7 — RAG Evaluation Engine, Model Registry, Training Monitor & Settings Polish (Verified & Complete)

#### Verified & Fixed
- **Full Backend Test Suite Execution**: `56 passed, 0 failed, 0 skipped` across all 8 backend test modules (`test_datasets.py`, `test_documents.py`, `test_evaluations.py`, `test_experiments.py`, `test_health.py`, `test_models.py`, `test_projects.py`, `test_rag.py`).
- **TypeScript Strict Compliance**: `npx tsc --noEmit` verified with 0 errors.
- **Frontend Production Build Verification**: `npm run build` completed successfully (16 static & dynamic pages compiled).

#### Added
- Created RAG Evaluation Engine:
  - `backend/app/models/evaluation.py` and `backend/app/repositories/evaluation_repository.py` for MongoDB `evaluations` collection persistence.
  - Pydantic v2 schemas in `backend/app/schemas/evaluation.py` (`EvaluationRunRequest`, `TestCaseResult`, `EvaluationMetrics`, `EvaluationResponse`).
  - `EvaluationService` in `backend/app/services/evaluation_service.py` computing deterministic math for Faithfulness, Answer Relevance, Context Precision, and Context Recall.
  - REST API endpoints in `backend/app/api/v1/evaluations.py` (`POST /projects/{id}/evaluations/run`, `GET /projects/{id}/evaluations`, `GET /evaluations/{id}`).
- Created Model Registry & Real-Time Inference:
  - Extended `LocalStorageService.save_artifact` in `backend/app/services/storage_service.py` to store `.joblib` model binary files under `projects/{project_id}/models/{artifact_id}.joblib` with security path traversal safeguards.
  - Updated `MLTrainingService` & `ExperimentService` to serialize fitted scikit-learn pipeline/preprocessor artifacts using `joblib` during experiment runs.
  - Created `RegisteredModelEntity` and `ModelRepository` for MongoDB `models` collection.
  - Pydantic v2 schemas in `backend/app/schemas/model_registry.py` (`ModelRegisterRequest`, `ModelPredictRequest`, `ModelPredictResponse`, `RegisteredModelResponse`).
  - Created `ModelRegistryService` in `backend/app/services/model_registry_service.py` managing deterministic versioning (`v1.0`, `v1.1`), model loading, artifact download, and real-time prediction using the saved fitted pipeline (`POST /models/{id}/predict`).
  - REST API endpoints in `backend/app/api/v1/models.py`.
- Updated Frontend UI Pages:
  - Updated `frontend/src/lib/api.ts` with Phase 7 TypeScript interfaces and API methods.
  - Updated RAG Evaluation Dashboard (`/evaluations`) with project selector, metric cards (Faithfulness, Answer Relevance, Context Precision, Context Recall), benchmark execution form, and historical evaluation runs table.
  - Updated Model Registry Dashboard (`/models`) with project selector, model publication modal, version tags, file download links, and interactive real-time prediction drawer.
  - Updated Training Jobs Monitor (`/training`) with active queue statistics (Running, Queued, Completed, Failed) and execution history table.
  - Updated Settings & Infrastructure Status (`/settings`) with theme toggle and live backend diagnostics for FastAPI, MongoDB, Qdrant, Embedding Service, and local storage.
- Created Pytest Test Suites:
  - `backend/tests/test_evaluations.py` testing deterministic evaluation formulas, benchmark lifecycle, and cross-project isolation.
  - `backend/tests/test_models.py` testing model registration, versioning, artifact persistence, download, real-time prediction, validation, and security safeguards.

## [0.6.0] - 2026-08-27

### Phase 6 — Hybrid RAG Retrieval + Answer Generation (Verified & Complete)

#### Verified & Fixed
- **Full Backend Test Suite Execution**: `51 passed, 0 failed, 0 skipped` across all backend test modules (`test_datasets.py`, `test_documents.py`, `test_experiments.py`, `test_health.py`, `test_projects.py`, `test_rag.py`).
- **Qdrant v1.19+ API Compatibility**: Updated `QdrantVectorStore.search_dense` to use `self.client.query_points(...)` returning `.points`.
- **TypeScript Strict Compliance**: `npx tsc --noEmit` verified with 0 errors.
- **Frontend Production Build Verification**: `npm run build` completed successfully (13 static & dynamic pages compiled).

#### Added
- Added Phase 6 RAG and LLM provider settings to `backend/app/core/config.py` and `.env.example` (`LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL`, `LLM_API_KEY`, `RAG_TOP_K_DENSE`, `RAG_TOP_K_BM25`, `RAG_TOP_K_FUSION`, `RAG_TOP_K_CONTEXT`, `RAG_RRF_K`, `RAG_MAX_CONTEXT_CHARS`, `RAG_MIN_RELEVANCE_SCORE`).
- Created Pydantic v2 schemas in `backend/app/schemas/rag.py` (`SearchQuery`, `RetrievedChunk`, `RetrievalResult`, `Citation`, `RAGAnswer`, `ChatMessage`, `ChatRequest`, `ChatResponse`, `RAGHealthResponse`).
- Created `BM25Retriever` in `backend/app/services/retrieval/bm25_retriever.py` implementing Okapi BM25 ($k_1=1.5$, $b=0.75$, deterministic regex word tokenization, project filtering).
- Extended `QdrantVectorStore` in `backend/app/services/vector_store.py` with `search_dense` for semantic vector search with payload metadata filters.
- Created `HybridRetriever` in `backend/app/services/retrieval/hybrid_retriever.py` implementing Reciprocal Rank Fusion ($RRF = \sum \frac{1}{k + rank}$), chunk deduplication, origin tracking (`dense`, `sparse`, `hybrid`), and deterministic tie-breaking.
- Created `Reranker` ABC and `IdentityReranker` in `backend/app/services/retrieval/reranker.py`.
- Created `ContextBuilder` in `backend/app/services/context_builder.py` formatting structured, bounded prompt context with source headers `[SOURCE N]` and character budget limits.
- Created LLM Provider Abstraction in `backend/app/services/llm/`:
  - `base.py` (`LLMProvider` interface)
  - `ollama.py` (`OllamaProvider` REST client)
  - `openai.py` (`OpenAIProvider` REST client)
  - `test_provider.py` (`TestLLMProvider` deterministic provider for unit tests)
  - `factory.py` (`LLMFactory` provider resolver)
- Created `RAGService` in `backend/app/services/rag_service.py` orchestrating hybrid search, context selection, grounded answer generation, citation extraction/validation, and prompt injection boundaries.
- Created `ConversationModel`, `MessageModel` in `backend/app/models/conversation.py` and `ConversationRepository` in `backend/app/repositories/conversation_repository.py` with MongoDB indexes.
- Created REST API endpoints in `backend/app/api/v1/rag.py`:
  - `POST /api/v1/projects/{project_id}/rag/search` (Hybrid search only, no LLM call)
  - `POST /api/v1/projects/{project_id}/rag/ask` (Full grounded RAG answer generation + thread logging)
  - `GET /api/v1/projects/{project_id}/rag/health` (Component connectivity check)
  - `POST /api/v1/projects/{project_id}/conversations` (Create chat thread)
  - `GET /api/v1/projects/{project_id}/conversations` (List project threads)
  - `GET /api/v1/conversations/{conversation_id}/messages` (Get thread messages)
- Updated `frontend/src/lib/api.ts` with Phase 6 RAG methods (`searchRag`, `askRag`, `fetchRagHealth`, `createConversation`, `fetchConversations`, `fetchMessages`).
- Updated RAG AI Copilot UI (`/chat`) with project selector, infrastructure health banner, conversation thread sidebar, message timeline, formatted answers, clickable citation badges, interactive citation drawer, and developer debug drawer.
- Created comprehensive test suite `backend/tests/test_rag.py` verifying BM25, Qdrant dense, RRF fusion, context builder, LLM providers, search API, ask API, citation validation, prompt injection defense, cross-project isolation security, and conversation management.

## [0.5.0] - 2026-08-27


### Phase 5 — Knowledge Base + Document Ingestion + Vector Indexing Foundation (Verified & Complete)

#### Verified & Fixed
- **Qdrant Vector Database Container**: Deployed & verified Docker container `bheem-qdrant` (`qdrant/qdrant:latest`) on HTTP port `6333` and gRPC port `6334`.
- **Full Test Suite Execution**: `44 passed, 0 failed, 0 skipped` (health, projects, datasets, ML experiments, and document ingestion/vector indexing).
- **TypeScript Strict Compliance**: `npx tsc --noEmit` verified with 0 errors.
- **Frontend Production Build Verification**: `npm run build` completed successfully (14 static & dynamic pages compiled).

#### Added
- Added dependencies: `qdrant-client` (v1.19.0), `sentence-transformers` (v6.0.0), `torch` (v2.13.0), `pypdf` (v5.0.0), `python-docx` (v1.2.0) to `backend/requirements.txt`.
- Added Qdrant & Embedding configuration to `backend/app/core/config.py` (`QDRANT_URL`, `QDRANT_COLLECTION_PREFIX`, `EMBEDDING_MODEL`, `EMBEDDING_DIMENSION`, `MAX_DOCUMENT_SIZE_MB`, `CHUNK_SIZE`, `CHUNK_OVERLAP`).
- Created `DocumentModel` and Pydantic v2 schemas (`DocumentResponse`, `DocumentChunkResponse`, `DocumentUpdate`).
- Created `DocumentRepository` in `backend/app/repositories/document_repository.py` with MongoDB indexes on `project_id`, `created_at`, `status`, and compound `(project_id, created_at)`.
- Extended `StorageService.save_document` saving files securely to `storage/uploads/projects/{project_id}/documents/{document_id}.{ext}` with path traversal protection.
- Created Extractor Suite in `backend/app/services/document_extractors/`:
  - `pdf_extractor.py` (`pypdf.PdfReader` with page boundary preservation)
  - `docx_extractor.py` (`python-docx` with heading/paragraph structure tracking)
  - `txt_extractor.py` (UTF-8 plain text with normalization)
  - `md_extractor.py` (Markdown header `#`, `##` section tracking)
  - `factory.py` (Magic byte & MIME content validation)
- Created `ChunkingService` in `backend/app/services/chunking_service.py` implementing deterministic sliding window chunking with metadata preservation (chunk_id, page_number, section, character_start, character_end).
- Created `EmbeddingService` in `backend/app/services/embedding_service.py` wrapping `SentenceTransformer` (`all-MiniLM-L6-v2`, 384 dimensions, normalized, CPU-safe, process-singleton).
- Created `QdrantVectorStore` in `backend/app/services/vector_store.py` handling collection initialization (`bheem_docs`), payload indexing (`project_id`, `document_id`, `chunk_id`, `text`, metadata), and point deletion.
- Created `KnowledgeBaseService` in `backend/app/services/knowledge_base_service.py` orchestrating document ingestion lifecycle (`uploaded` → `processing` → `indexing` → `ready`) and compensating cleanup on failure.
- Created REST API endpoints in `backend/app/api/v1/documents.py`:
  - `POST /api/v1/projects/{project_id}/documents`
  - `GET /api/v1/projects/{project_id}/documents`
  - `GET /api/v1/documents/{document_id}`
  - `GET /api/v1/documents/{document_id}/chunks`
  - `PATCH /api/v1/documents/{document_id}`
  - `DELETE /api/v1/documents/{document_id}`
  - `GET /api/v1/health/vector-db`
- Updated Knowledge Base UI (`/knowledge-base`) with project selector, Qdrant health banner, upload modal with drag-and-drop, document status badges, and deletion actions.
- Created Document Chunk Inspector UI (`/knowledge-base/[id]`) displaying metadata cards, searchable chunk list, character bounds, section headings, and page numbers.
- Created test suite `backend/tests/test_documents.py` covering PDF/DOCX/TXT/MD extraction, chunking, embeddings, Qdrant indexing, deletion lifecycle, and security validation.

## [0.4.0] - 2026-08-27


### Phase 4 — ML Pipeline + Experiment Tracking (Verified & Complete)

#### Verified & Fixed
- **MongoDB Event-Loop Lifecycle Fix**: Resolved `RuntimeError: Cannot use AsyncMongoClient in different event loop` by scoping PyMongo test fixtures to function level in `backend/tests/conftest.py`.
- **Full Backend Test Suite Execution**: 35 passed, 0 failed, 0 skipped against live Docker `mongo:7.0` container on port 27017.
- **Frontend Favicon & Windows Drive Build Fix**: Resolved Webpack `readlink EISDIR` error on Windows external drive volume by migrating `favicon.ico` to `public/` and introducing `patch-readlink.js` node preload script.
- **Frontend Production Build Verification**: `npm run build` completed successfully (14 static & dynamic pages compiled).
- **TypeScript Strict Compliance**: `npx tsc --noEmit` verified with 0 errors.

#### Added
- Added `scikit-learn` (v1.9.0) and `numpy` (v2.4.6) to `backend/requirements.txt`.
- Added `MAX_TRAINING_ROWS` safeguard configuration (default 50,000) to `backend/app/core/config.py`.
- Created `ExperimentModel` domain model and Pydantic v2 schemas (`ExperimentCreate`, `ExperimentUpdate`, `ExperimentResponse`, `ClassificationMetrics`, `RegressionMetrics`, `ConfusionMatrixData`).
- Created `ModelFactory` in `backend/app/services/ml/model_factory.py` with allowlist enforcement (`logistic_regression`, `random_forest_classifier`, `linear_regression`, `random_forest_regressor`) and hyperparameter validation.
- Created `PreprocessingPipelineBuilder` in `backend/app/services/ml/preprocessor.py` implementing `ColumnTransformer` (StandardScaler + OneHotEncoder with `handle_unknown="ignore"`) fitted strictly on `X_train` to eliminate data leakage.
- Created `Evaluator` in `backend/app/services/ml/evaluator.py` computing real scikit-learn metrics for Classification (Accuracy, Precision, Recall, F1 with `macro`/`binary` averaging, ROC-AUC `ovr`, N×N Confusion Matrix grid) and Regression (MAE, MSE, RMSE, R²).
- Created `MLTrainingService` in `backend/app/services/ml_training_service.py` handling dataset reading via `StorageService`, row limit safeguard, train/test split with `test_size` & `random_state`, classification stratification, model fitting, and metric evaluation.
- Created `ExperimentRepository` and `ExperimentService` managing lifecycle states (`created` -> `training` -> `completed` / `failed`), project/dataset ownership validation, and dataset `ready` status check.
- Created REST API endpoints in `backend/app/api/v1/experiments.py`:
  - `POST /api/v1/projects/{project_id}/experiments`
  - `GET /api/v1/projects/{project_id}/experiments`
  - `GET /api/v1/experiments/{experiment_id}`
  - `POST /api/v1/experiments/{experiment_id}/run`
  - `PATCH /api/v1/experiments/{experiment_id}`
  - `DELETE /api/v1/experiments/{experiment_id}`
- Extended `frontend/src/lib/api.ts` with Experiment API methods (`fetchProjectExperiments`, `createExperiment`, `runExperiment`, `fetchExperiment`, `deleteExperiment`).
- Updated Experiments Catalog UI (`/experiments`) with project/dataset selectors, 3-step experiment launcher wizard modal, status badges, and metric summary cards.
- Created Experiment Detail & Results UI (`/experiments/[id]`) displaying Classification cards, interactive N×N Confusion Matrix grid, Regression cards, and parameter configuration tables.
- Created test suite `backend/tests/test_experiments.py` with standalone unit tests and end-to-end integration tests verifying classification, regression, model allowlists, data leakage prevention, target validation, cross-project rejection, and 100% reproducible metrics within `1e-5` numerical tolerance.

## [0.3.0] - 2026-08-23
### Phase 3 — Dataset Management + Data Profiling

## [0.2.0] - 2026-08-23
### Phase 2 — FastAPI Backend + MongoDB Foundation

## [0.1.0] - 2026-08-22
### Architecture Consistency Audit & Documentation Reconciliation