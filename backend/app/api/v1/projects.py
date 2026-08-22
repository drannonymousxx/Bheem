from typing import List
from fastapi import APIRouter, Depends, Query, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.database import get_db
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    StandardResponse,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["Projects"])


def get_project_service(db: AsyncDatabase = Depends(get_db)) -> ProjectService:
    return ProjectService(db)


@router.post(
    "",
    response_model=StandardResponse[ProjectResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
)
async def create_project(
    payload: ProjectCreate,
    service: ProjectService = Depends(get_project_service),
):
    project = await service.create_project(payload)
    return StandardResponse(
        data=project,
        message="Project created successfully"
    )


@router.get(
    "",
    response_model=StandardResponse[List[ProjectResponse]],
    status_code=status.HTTP_200_OK,
    summary="List all projects",
)
async def list_projects(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=500, description="Pagination limit"),
    service: ProjectService = Depends(get_project_service),
):
    projects = await service.list_projects(skip=skip, limit=limit)
    return StandardResponse(
        data=projects,
        message="Projects retrieved successfully"
    )


@router.get(
    "/{project_id}",
    response_model=StandardResponse[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Get project details by ID",
)
async def get_project(
    project_id: str,
    service: ProjectService = Depends(get_project_service),
):
    project = await service.get_project(project_id)
    return StandardResponse(
        data=project,
        message="Project details retrieved successfully"
    )


@router.patch(
    "/{project_id}",
    response_model=StandardResponse[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Update project details",
)
async def update_project(
    project_id: str,
    payload: ProjectUpdate,
    service: ProjectService = Depends(get_project_service),
):
    project = await service.update_project(project_id, payload)
    return StandardResponse(
        data=project,
        message="Project updated successfully"
    )


@router.delete(
    "/{project_id}",
    response_model=StandardResponse[dict],
    status_code=status.HTTP_200_OK,
    summary="Delete a project",
)
async def delete_project(
    project_id: str,
    service: ProjectService = Depends(get_project_service),
):
    await service.delete_project(project_id)
    return StandardResponse(
        data={"id": project_id},
        message="Project deleted successfully"
    )
