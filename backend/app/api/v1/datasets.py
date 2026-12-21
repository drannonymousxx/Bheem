from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, Query, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.database import get_db
from app.core.config import settings
from app.schemas.project import StandardResponse
from app.schemas.dataset import (
    DatasetResponse,
    DatasetProfileResponse,
    DatasetUpdate,
)
from app.services.dataset_service import DatasetService

router = APIRouter(tags=["Datasets"])


def get_dataset_service(db: AsyncDatabase = Depends(get_db)) -> DatasetService:
    return DatasetService(db)


@router.post(
    "/projects/{project_id}/datasets",
    response_model=StandardResponse[DatasetResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Upload and profile a dataset (CSV / Parquet)",
)
async def upload_dataset(
    project_id: str,
    file: UploadFile = File(..., description="Dataset file (.csv or .parquet)"),
    name: Optional[str] = Form(None, description="Optional custom dataset name"),
    description: Optional[str] = Form(None, description="Optional dataset description"),
    service: DatasetService = Depends(get_dataset_service),
):
    max_size = settings.MAX_DATASET_SIZE_MB * 1024 * 1024
    file_bytes = await file.read(max_size + 1)
    if len(file_bytes) > max_size:
        raise HTTPException(status_code=413, detail="Dataset exceeds the upload size limit.")
    filename = file.filename or "dataset.csv"

    dataset = await service.upload_dataset(
        project_id_str=project_id,
        filename=filename,
        file_bytes=file_bytes,
        name=name,
        description=description,
    )

    return StandardResponse(
        data=dataset,
        message="Dataset uploaded and processed successfully"
    )


@router.get(
    "/projects/{project_id}/datasets",
    response_model=StandardResponse[List[DatasetResponse]],
    status_code=status.HTTP_200_OK,
    summary="List all datasets for a project",
)
async def list_project_datasets(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: DatasetService = Depends(get_dataset_service),
):
    datasets = await service.list_project_datasets(project_id, skip=skip, limit=limit)
    return StandardResponse(
        data=datasets,
        message="Project datasets retrieved successfully"
    )


@router.get(
    "/datasets/{dataset_id}",
    response_model=StandardResponse[DatasetResponse],
    status_code=status.HTTP_200_OK,
    summary="Get dataset metadata by ID",
)
async def get_dataset(
    dataset_id: str,
    service: DatasetService = Depends(get_dataset_service),
):
    dataset = await service.get_dataset(dataset_id)
    return StandardResponse(
        data=dataset,
        message="Dataset details retrieved successfully"
    )


@router.get(
    "/datasets/{dataset_id}/profile",
    response_model=StandardResponse[DatasetProfileResponse],
    status_code=status.HTTP_200_OK,
    summary="Get detailed schema and column profiling breakdown",
)
async def get_dataset_profile(
    dataset_id: str,
    service: DatasetService = Depends(get_dataset_service),
):
    profile = await service.get_dataset_profile(dataset_id)
    return StandardResponse(
        data=profile,
        message="Dataset profile breakdown retrieved successfully"
    )


@router.patch(
    "/datasets/{dataset_id}",
    response_model=StandardResponse[DatasetResponse],
    status_code=status.HTTP_200_OK,
    summary="Update dataset metadata",
)
async def update_dataset(
    dataset_id: str,
    payload: DatasetUpdate,
    service: DatasetService = Depends(get_dataset_service),
):
    dataset = await service.update_dataset(dataset_id, payload)
    return StandardResponse(
        data=dataset,
        message="Dataset updated successfully"
    )


@router.delete(
    "/datasets/{dataset_id}",
    response_model=StandardResponse[dict],
    status_code=status.HTTP_200_OK,
    summary="Delete a dataset and its storage file",
)
async def delete_dataset(
    dataset_id: str,
    service: DatasetService = Depends(get_dataset_service),
):
    await service.delete_dataset(dataset_id)
    return StandardResponse(
        data={"id": dataset_id},
        message="Dataset and associated storage file deleted successfully"
    )
