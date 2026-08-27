# Bheem — RAG (Retrieval-Augmented Generation) Architecture

## RAG Engine Overview (Phase 5-6)

*Note: The RAG engine is scheduled for Phases 5 and 6 after dataset management and ML pipelines are complete.*

The RAG pipeline provides context-grounded AI responses using uploaded documents (PDF, Markdown, TXT).

## RAG Flow & Topology

```
User Query
    │
    ▼
Query Preprocessing & Intent Routing
    │
    ├────────────────────────────────┐
    ▼                                ▼
Dense Retrieval (Qdrant)    Sparse Retrieval (BM25)
    │                                │
    └────────────────┬───────────────┘
                     ▼
             Hybrid Reciprocal Rank Fusion (RRF)
                     │
                     ▼
             Cross-Encoder Reranking
                     │
                     ▼
             Context Window Construction
                     │
                     ▼
             LLM Generation + Citations
                     │
                     ▼
             Answer & Citation Rendering in Next.js UI
```

## RAG Ingestion Pipeline Status (Phase 5 Completed)

Phase 5 establishes the complete document ingestion, text extraction, chunking, embedding, and vector database indexing foundation:

1. **Document Validation**: MIME/content signature checks and file extension verification (.pdf, .docx, .txt, .md, max 25MB).
2. **Local Storage**: Storage via `StorageService.save_document` under `storage/uploads/projects/{project_id}/documents/{document_id}.{ext}`.
3. **MongoDB Metadata**: Saved in `documents` collection with status lifecycle (`uploaded` → `processing` → `indexing` → `ready` / `failed`).
4. **Text Extractors**: Modular parser suite (`PDFExtractor` via `pypdf`, `DOCXExtractor` via `python-docx`, `TXTExtractor`, `MDExtractor`) preserving page boundaries and section headings.
5. **Deterministic Chunking**: Sliding-window chunker (`ChunkingService`, size=500, overlap=50) preserving page numbers, section headers, character bounds, and stable chunk IDs (`{document_id}_chunk_{index}`).
6. **SentenceTransformers Embeddings**: Reusable `EmbeddingService` loading `all-MiniLM-L6-v2` (384 dimensions, normalized, CPU-safe).
7. **Qdrant Vector Database**: Collection strategy using `QDRANT_COLLECTION_PREFIX` (`bheem_docs`). Point payload contains `project_id`, `document_id`, `chunk_id`, `chunk_index`, `text`, `page_number`, `section`, `character_start`, `character_end`, and `embedding_model`. Strict payload filtering guarantees cross-project isolation.
8. **Compensating Cleanup**: Transactional cleanup on ingestion failure ensuring zero orphaned storage files or partial vector points.