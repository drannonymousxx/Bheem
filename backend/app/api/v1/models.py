from typing import List
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import FileResponse
from pymongo.asynchronous.database import AsyncDatabase

from app.core.database import get_db
from app.schemas.project import StandardResponse
from app.schemas.model_registry import (
    ModelRegisterRequest,
    ModelPredictRequest,
    ModelPredictResponse,
    RegisteredModelResponse,
)
from app.services.model_registry_service import ModelRegistryService
from app.services.storage_service import LocalStorageService

router = APIRouter(tags=["Model Registry"])


def get_model_registry_service(db: AsyncDatabase = Depends(get_db)) -> ModelRegistryService:
    return ModelRegistryService(db=db, storage_service=LocalStorageService())


@router.post(
    "/projects/{project_id}/models/register",
    response_model=StandardResponse[RegisteredModelResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register a completed experiment model into the registry",
)
async def register_model(
    project_id: str,
    payload: ModelRegisterRequest,
    service: ModelRegistryService = Depends(get_model_registry_service),
):
    res = await service.register_model(project_id, payload)
    return StandardResponse(data=res, message="Model registered successfully in registry")


@router.get(
    "/projects/{project_id}/models",
    response_model=StandardResponse[List[RegisteredModelResponse]],
    status_code=status.HTTP_200_OK,
    summary="List registered models for a project",
)
async def list_models(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: ModelRegistryService = Depends(get_model_registry_service),
):
    res = await service.list_project_models(project_id, skip=skip, limit=limit)
    return StandardResponse(data=res, message="Registered models retrieved successfully")


@router.get(
    "/models/{model_id}",
    response_model=StandardResponse[RegisteredModelResponse],
    status_code=status.HTTP_200_OK,
    summary="Get details of a registered model",
)
async def get_model(
    model_id: str,
    service: ModelRegistryService = Depends(get_model_registry_service),
):
    res = await service.get_model(model_id)
    return StandardResponse(data=res, message="Model detail retrieved successfully")


@router.get(
    "/models/{model_id}/download",
    summary="Download binary model artifact file (.joblib)",
)
async def download_model(
    model_id: str,
    service: ModelRegistryService = Depends(get_model_registry_service),
):
    abs_path, filename = await service.get_artifact_file(model_id)
    return FileResponse(
        path=abs_path,
        media_type="application/octet-stream",
        filename=filename,
    )


@router.post(
    "/models/{model_id}/predict",
    response_model=StandardResponse[ModelPredictResponse],
    status_code=status.HTTP_200_OK,
    summary="Run real-time inference prediction on input feature vectors",
)
async def predict(
    model_id: str,
    payload: ModelPredictRequest,
    service: ModelRegistryService = Depends(get_model_registry_service),
):
    res = await service.predict(model_id, payload)
    return StandardResponse(data=res, message="Model prediction completed successfully")
