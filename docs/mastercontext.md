# Bheem — Master Context

## Executive Summary

Bheem is a unified Desktop/Web AI and Data Science workspace built as an interactive platform for dataset ingestion, ML model training, experiment tracking, and Retrieval-Augmented Generation (RAG).

The core objective is to deliver a seamless, high-performance web experience for data practitioners while keeping the architecture modular, readable, and incrementally buildable.

## Architectural Principles

1. **Incremental Execution**: Build features strictly in phases. Avoid over-engineering or creating premature abstractions for later phases (e.g. do not introduce Qdrant vector indexing or model training pipelines during early UI setup).
2. **Frontend-Independent Backend**: FastAPI provides a complete REST API contract. The web frontend (Next.js) consumes this API via HTTP. Future mobile clients (Flutter or React Native) will consume the exact same backend endpoints without requiring backend refactoring.
3. **MongoDB as Primary Application Store**: Application metadata, user profiles, project details, dataset catalog entries, experiment metrics, and RAG chat histories reside in MongoDB. MongoDB was deliberately chosen as a key learning objective and primary data store.
4. **Separation of Storage Concerns**: MongoDB stores document metadata and state. Raw binary files, dataset CSVs, model artifacts, and PDF documents are persisted in object storage (local filesystem during dev, S3-compatible later).
5. **No Synthetic Data/Metrics**: All metrics displayed in UI modules must stem from actual computations performed by the backend or data pipelines.

## Stack Overview

- **Primary Client**: Next.js App Router, React 18+, TypeScript, Tailwind CSS
- **API Engine**: Python 3.11+, FastAPI, Pydantic v2
- **Persistence**: MongoDB, Qdrant (Vector storage during RAG phase)
- **ML / AI Ecosystem**: Pandas, Polars, Scikit-Learn, XGBoost, LightGBM, SHAP, Hugging Face

## Phased Implementation Roadmap

- **Phase 1**: Next.js Frontend Shell, Design System, Navigation, and Theme Engine.
- **Phase 2**: FastAPI Backend Boilerplate, Core REST Routes, MongoDB Motor Driver Integration.
- **Phase 3**: Dataset Management, File Uploads, Profiling, Clean Data Pipelines.
- **Phase 4**: ML Pipeline (Classification/Regression), Training Jobs, Experiment Metrics logging.
- **Phase 5**: Knowledge Base Management & Qdrant Vector Indexing.
- **Phase 6**: Advanced RAG (Hybrid Search, BM25 + Dense Retrieval, Reranking, Evaluation).
- **Phase 7**: Model Fine-Tuning (LoRA / QLoRA) & Production Polish.
