from datetime import datetime, timezone
from typing import List
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.models.project import ProjectModel
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse


class ProjectService:
    def __init__(self, db: AsyncDatabase):
        self.repository = ProjectRepository(db)

    @staticmethod
    def _parse_object_id(id_str: str) -> ObjectId:
        if not ObjectId.is_valid(id_str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid project ID format: '{id_str}'"
            )
        return ObjectId(id_str)

    @staticmethod
    def _to_response_schema(doc: dict) -> ProjectResponse:
        return ProjectResponse(
            id=str(doc["_id"]),
            name=doc["name"],
            description=doc.get("description"),
            user_id=str(doc["user_id"]) if doc.get("user_id") else None,
            tags=doc.get("tags", []),
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )

    async def create_project(self, payload: ProjectCreate) -> ProjectResponse:
        now = datetime.now(timezone.utc)
        project_model = ProjectModel(
            name=payload.name,
            description=payload.description,
            tags=payload.tags,
            created_at=now,
            updated_at=now,
        )
        created_doc = await self.repository.create(project_model.to_dict())
        return self._to_response_schema(created_doc)

    async def get_project(self, project_id_str: str) -> ProjectResponse:
        obj_id = self._parse_object_id(project_id_str)
        doc = await self.repository.get_by_id(obj_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found"
            )
        return self._to_response_schema(doc)

    async def list_projects(self, skip: int = 0, limit: int = 100) -> List[ProjectResponse]:
        docs = await self.repository.list_all(skip=skip, limit=limit)
        return [self._to_response_schema(doc) for doc in docs]

    async def update_project(self, project_id_str: str, payload: ProjectUpdate) -> ProjectResponse:
        obj_id = self._parse_object_id(project_id_str)
        
        update_dict = payload.model_dump(exclude_unset=True)
        if not update_dict:
            # Nothing to update, return current project
            return await self.get_project(project_id_str)

        update_dict["updated_at"] = datetime.now(timezone.utc)

        updated_doc = await self.repository.update(obj_id, update_dict)
        if not updated_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found"
            )
        return self._to_response_schema(updated_doc)

    async def delete_project(self, project_id_str: str) -> None:
        obj_id = self._parse_object_id(project_id_str)
        deleted = await self.repository.delete(obj_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found"
            )
