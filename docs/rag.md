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

## Storage Separation for RAG

- **MongoDB `chunks` collection**: Stores text content, document parent ID, start/end character offsets, page numbers, and chunk metadata.
- **Qdrant Vector Database**: Stores dense vector embeddings corresponding to each chunk ID for high-speed similarity search.
- **Object Storage**: Stores raw source PDF and text files.