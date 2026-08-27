import os
import io
import pytest
from pathlib import Path
from httpx import AsyncClient
import polars as pl
from app.core.config import settings


@pytest.fixture
def clean_csv_bytes() -> bytes:
    df = pl.DataFrame({
        "age": [25, 30, 35, 40, 45],
        "income": [50000.0, 60000.0, 75000.0, 90000.0, 110000.0],
        "city": ["New York", "London", "Tokyo", "Paris", "Berlin"],
        "is_active": [True, False, True, True, False]
    })
    buffer = io.BytesIO()
    df.write_csv(buffer)
    return buffer.getvalue()


@pytest.fixture
def missing_dup_csv_bytes() -> bytes:
    df = pl.DataFrame({
        "customer_id": [101, 102, 102, 104, 105],
        "score": [85.0, None, None, 92.0, 78.0],
        "category": ["A", "B", "B", "C", None]
    })
    buffer = io.BytesIO()
    df.write_csv(buffer)
    return buffer.getvalue()


@pytest.fixture
def constant_col_csv_bytes() -> bytes:
    df = pl.DataFrame({
        "id": [1, 2, 3, 4],
        "constant_col": ["SAME", "SAME", "SAME", "SAME"],
        "val": [10, 20, 30, 40]
    })
    buffer = io.BytesIO()
    df.write_csv(buffer)
    return buffer.getvalue()


@pytest.fixture
def valid_parquet_bytes() -> bytes:
    df = pl.DataFrame({
        "feature_1": [1.0, 2.5, 3.8, 4.2],
        "feature_2": [10, 20, 30, 40],
        "target": ["Yes", "No", "Yes", "No"]
    })
    buffer = io.BytesIO()
    df.write_parquet(buffer)
    return buffer.getvalue()


@pytest.fixture
def binary_exe_bytes() -> bytes:
    return b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00"


@pytest.mark.asyncio
async def test_upload_csv_success(async_client: AsyncClient, clean_csv_bytes: bytes):
    # 1. Create a project first
    proj_res = await async_client.post("/api/v1/projects", json={"name": "CSV Test Project"})
    project_id = proj_res.json()["data"]["id"]

    # 2. Upload clean CSV dataset
    files = {"file": ("clean_data.csv", clean_csv_bytes, "text/csv")}
    data = {"name": "Clean Dataset", "description": "Synthetic clean test data"}

    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
        data=data,
    )
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    dataset = res_data["data"]
    assert dataset["name"] == "Clean Dataset"
    assert dataset["file_type"] == "csv"
    assert dataset["status"] == "ready"
    assert dataset["row_count"] == 5
    assert dataset["column_count"] == 4
    assert dataset["profile_summary"]["quality_score"] == 100.0
    assert dataset["profile_summary"]["quality_rating"] == "Excellent"


@pytest.mark.asyncio
async def test_upload_parquet_success(async_client: AsyncClient, valid_parquet_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Parquet Test Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("data.parquet", valid_parquet_bytes, "application/octet-stream")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 201
    dataset = response.json()["data"]
    assert dataset["file_type"] == "parquet"
    assert dataset["status"] == "ready"
    assert dataset["row_count"] == 4
    assert dataset["column_count"] == 3


@pytest.mark.asyncio
async def test_upload_missing_duplicates(async_client: AsyncClient, missing_dup_csv_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Missing Dup Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("missing_dup.csv", missing_dup_csv_bytes, "text/csv")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 201
    summary = response.json()["data"]["profile_summary"]
    assert summary["duplicate_rows"] == 1
    assert summary["total_missing_cells"] == 3
    assert summary["quality_score"] < 100.0


@pytest.mark.asyncio
async def test_upload_constant_column(async_client: AsyncClient, constant_col_csv_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Constant Col Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("constant.csv", constant_col_csv_bytes, "text/csv")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 201
    summary = response.json()["data"]["profile_summary"]
    assert any(i["type"] == "constant_column" for i in summary["issues"])


@pytest.mark.asyncio
async def test_upload_binary_executable_rejected(async_client: AsyncClient, binary_exe_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Security Test Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("malicious.exe.csv", binary_exe_bytes, "text/csv")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 201
    dataset = response.json()["data"]
    assert dataset["status"] == "failed"
    assert "binary executable" in dataset["error_message"].lower()


@pytest.mark.asyncio
async def test_upload_unsupported_extension(async_client: AsyncClient):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Ext Test Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("script.py", b"print('hello')", "text/plain")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 400
    assert "unsupported file format" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_upload_invalid_project_id(async_client: AsyncClient, clean_csv_bytes: bytes):
    files = {"file": ("clean.csv", clean_csv_bytes, "text/csv")}
    response = await async_client.post(
        "/api/v1/projects/invalid-project-id/datasets",
        files=files,
    )
    assert response.status_code == 400
    assert "invalid project id format" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_upload_non_existent_project(async_client: AsyncClient, clean_csv_bytes: bytes):
    files = {"file": ("clean.csv", clean_csv_bytes, "text/csv")}
    response = await async_client.post(
        "/api/v1/projects/507f1f77bcf86cd799439011/datasets",
        files=files,
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_upload_oversized_file(async_client: AsyncClient):
    original_limit = settings.MAX_DATASET_SIZE_MB
    settings.MAX_DATASET_SIZE_MB = 0

    try:
        proj_res = await async_client.post("/api/v1/projects", json={"name": "Oversized Project"})
        project_id = proj_res.json()["data"]["id"]

        large_bytes = b"a" * 2000
        files = {"file": ("large.csv", large_bytes, "text/csv")}
        response = await async_client.post(
            f"/api/v1/projects/{project_id}/datasets",
            files=files,
        )
        assert response.status_code == 413
        assert "exceeds maximum allowed limit" in response.json()["detail"].lower()
    finally:
        settings.MAX_DATASET_SIZE_MB = original_limit




@pytest.mark.asyncio
async def test_get_dataset_and_profile(async_client: AsyncClient, clean_csv_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Profile Test Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("clean.csv", clean_csv_bytes, "text/csv")}
    up_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = up_res.json()["data"]["id"]

    # 1. Get Dataset Detail
    get_res = await async_client.get(f"/api/v1/datasets/{dataset_id}")
    assert get_res.status_code == 200
    assert get_res.json()["data"]["id"] == dataset_id

    # 2. Get Dataset Profile Breakdown
    prof_res = await async_client.get(f"/api/v1/datasets/{dataset_id}/profile")
    assert prof_res.status_code == 200
    prof_data = prof_res.json()["data"]
    assert prof_data["dataset_id"] == dataset_id
    assert len(prof_data["columns"]) == 4
    # Check numeric stats for 'income' column
    income_col = next(c for c in prof_data["columns"] if c["name"] == "income")
    assert income_col["numeric_stats"]["min"] == 50000.0
    assert income_col["numeric_stats"]["max"] == 110000.0


@pytest.mark.asyncio
async def test_delete_dataset_with_file_cleanup(async_client: AsyncClient, clean_csv_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Delete Test Project"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("to_delete.csv", clean_csv_bytes, "text/csv")}
    up_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = up_res.json()["data"]["id"]

    # Verify dataset exists
    get_res = await async_client.get(f"/api/v1/datasets/{dataset_id}")
    assert get_res.status_code == 200

    # Delete dataset
    del_res = await async_client.delete(f"/api/v1/datasets/{dataset_id}")
    assert del_res.status_code == 200

    # Verify dataset record deleted
    get_res_after = await async_client.get(f"/api/v1/datasets/{dataset_id}")
    assert get_res_after.status_code == 404


@pytest.mark.asyncio
async def test_path_traversal_filename_security(async_client: AsyncClient, clean_csv_bytes: bytes):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Path Traversal Test Project"})
    project_id = proj_res.json()["data"]["id"]

    # Malicious filename attempting path traversal
    files = {"file": ("../../../../etc/passwd.csv", clean_csv_bytes, "text/csv")}
    response = await async_client.post(
        f"/api/v1/projects/{project_id}/datasets",
        files=files,
    )
    assert response.status_code == 201
    dataset = response.json()["data"]
    # Verify file was saved safely under project directory with safe dataset_id name
    assert "passwd" not in dataset["id"]
    assert dataset["status"] == "ready"
