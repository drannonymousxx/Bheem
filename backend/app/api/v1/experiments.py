from typing import List
from fastapi import APIRouter, Depends, Query, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.database import get_db
from app.schemas.project import StandardResponse
from app.schemas.experiment import (
    ExperimentCreate,
    ExperimentUpdate,
    ExperimentResponse,
)
from app.services.experiment_service import ExperimentService

router = APIRouter(tags=["Experiments"])


def get_experiment_service(db: AsyncDatabase = Depends(get_db)) -> ExperimentService:
    return ExperimentService(db)


@router.post(
    "/projects/{project_id}/experiments",
    response_model=StandardResponse[ExperimentResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new ML experiment configuration",
)
async def create_experiment(
    project_id: str,
    payload: ExperimentCreate,
    service: ExperimentService = Depends(get_experiment_service),
):
    experiment = await service.create_experiment(project_id, payload)
    return StandardResponse(
        data=experiment,
        message="Experiment configuration created successfully"
    )


@router.get(
    "/projects/{project_id}/experiments",
    response_model=StandardResponse[List[ExperimentResponse]],
    status_code=status.HTTP_200_OK,
    summary="List all experiments for a project",
)
async def list_project_experiments(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: ExperimentService = Depends(get_experiment_service),
):
    experiments = await service.list_project_experiments(project_id, skip=skip, limit=limit)
    return StandardResponse(
        data=experiments,
        message="Project experiments retrieved successfully"
    )


@router.get(
    "/experiments/{experiment_id}",
    response_model=StandardResponse[ExperimentResponse],
    status_code=status.HTTP_200_OK,
    summary="Get experiment details and metrics by ID",
)
async def get_experiment(
    experiment_id: str,
    service: ExperimentService = Depends(get_experiment_service),
):
    experiment = await service.get_experiment(experiment_id)
    return StandardResponse(
        data=experiment,
        message="Experiment details retrieved successfully"
    )


@router.post(
    "/experiments/{experiment_id}/run",
    response_model=StandardResponse[ExperimentResponse],
    status_code=status.HTTP_200_OK,
    summary="Execute ML model training and evaluation run",
)
async def run_experiment(
    experiment_id: str,
    service: ExperimentService = Depends(get_experiment_service),
):
    experiment = await service.run_experiment(experiment_id)
    return StandardResponse(
        data=experiment,
        message="Experiment training run completed successfully"
    )


@router.patch(
    "/experiments/{experiment_id}",
    response_model=StandardResponse[ExperimentResponse],
    status_code=status.HTTP_200_OK,
    summary="Update experiment metadata",
)
async def update_experiment(
    experiment_id: str,
    payload: ExperimentUpdate,
    service: ExperimentService = Depends(get_experiment_service),
):
    experiment = await service.update_experiment(experiment_id, payload)
    return StandardResponse(
        data=experiment,
        message="Experiment metadata updated successfully"
    )


@router.delete(
    "/experiments/{experiment_id}",
    response_model=StandardResponse[dict],
    status_code=status.HTTP_200_OK,
    summary="Delete an experiment",
)
async def delete_experiment(
    experiment_id: str,
    service: ExperimentService = Depends(get_experiment_service),
):
    await service.delete_experiment(experiment_id)
    return StandardResponse(
        data={"id": experiment_id},
        message="Experiment deleted successfully"
    )
