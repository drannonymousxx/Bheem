# Bheem — Data Pipeline & Profiling Architecture

## Overview

The data pipeline ingests raw dataset uploads (CSV and Parquet), validates file content, stores dataset binary files securely in local file storage, computes schema profiling using Polars (with Pandas fallback), and evaluates a 100% deterministic data quality score.

## Data Ingestion & Storage Workflow

1. **Upload Request**: Handled via `POST /api/v1/projects/{project_id}/datasets` (multipart/form-data).
2. **Project Validation**: Verifies `project_id` format and confirms project existence in MongoDB.
3. **Format & Size Validation**:
   - Enforces configurable size limit `MAX_DATASET_SIZE_MB` (default 100 MB). Returns `413 Payload Too Large` if exceeded.
   - Validates file extensions (`.csv`, `.parquet`).
   - Content check rejects binary executables (`.exe` / `MZ` magic header), scripts, and archives.
4. **Storage Abstraction**: `LocalStorageService` saves dataset binary to `storage/uploads/projects/{project_id}/{dataset_id}.{ext}`.
   - Uses generated safe storage filename (`{dataset_id}.{ext}`) to eliminate path traversal and collisions.
5. **Data Profiling Engine**:
   - Primary Engine: **Polars** (`polars.read_csv`, `polars.read_parquet`).
   - Fallback Engine: **Pandas** for edge-case text parsing.
   - Computes row count, column count, duplicate rows count, missing cell counts, data types.
   - For numeric columns: min, max, mean, median, standard deviation.
   - For categorical columns: top 10 value frequencies (bounded output).
6. **Deterministic Data Quality Score Formula**:
   - Base Score = 100.0
   - Missing Penalty: `(total_missing_cells / total_cells) * 40.0`
   - Duplicate Penalty: `(duplicate_rows / row_count) * 30.0`
   - Constant Column Penalty: `5.0` points per column with 0 variance.
   - High Cardinality Text Penalty: `5.0` points per text column with >90% unique values (where `rows > 20`).
   - `quality_score = max(0.0, min(100.0, round(score, 1)))`
   - Ratings:
     - `>= 90.0`: Excellent
     - `>= 75.0`: Good
     - `>= 50.0`: Fair
     - `< 50.0`: Poor
7. **MongoDB Catalog Record**: Saves dataset document with status lifecycle (`uploaded` -> `processing` -> `ready` / `failed`).

## Deletion Cleanup Strategy

Non-atomic deletion workflow:
1. Fetch dataset metadata from MongoDB.
2. Attempt physical file deletion from disk storage (`LocalStorageService.delete()`). If file is already absent, treat as clean.
3. Delete MongoDB dataset document record.
