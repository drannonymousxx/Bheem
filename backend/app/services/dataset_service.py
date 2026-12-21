from datetime import datetime, timezone
from typing import List, Optional
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import settings
from app.models.dataset import DatasetModel
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.project_repository import ProjectRepository
from app.services.storage_service import StorageService, LocalStorageService
from app.services.profiler_service import ProfilerService
from app.schemas.dataset import (
    DatasetResponse,
    DatasetProfileResponse,
    DatasetUpdate,
    DatasetSummaryProfile,
    ColumnProfile,
)


class DatasetService:
    def __init__(self, db: AsyncDatabase, storage_service: Optional[StorageService] = None):
        self.db = db
        self.dataset_repo = DatasetRepository(db)
        self.project_repo = ProjectRepository(db)
        self.storage_service = storage_service or LocalStorageService()
        self.profiler_service = ProfilerService()

    @staticmethod
    def _parse_object_id(id_str: str, resource_name: str = "dataset") -> ObjectId:
        if not ObjectId.is_valid(id_str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid {resource_name} ID format: '{id_str}'"
            )
        return ObjectId(id_str)

    @staticmethod
    def _to_response_schema(doc: dict) -> DatasetResponse:
        profile_summary = None
        if doc.get("profile") and "summary" in doc["profile"]:
            profile_summary = DatasetSummaryProfile(**doc["profile"]["summary"])

        return DatasetResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            name=doc["name"],
            description=doc.get("description"),
            original_filename=doc["original_filename"],
            file_type=doc["file_type"],
            file_size=doc["file_size"],
            status=doc.get("status", "uploaded"),
            error_message=doc.get("error_message"),
            row_count=doc.get("row_count", 0),
            column_count=doc.get("column_count", 0),
            profile_summary=profile_summary,
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )

    async def upload_dataset(
        self,
        project_id_str: str,
        filename: str,
        file_bytes: bytes,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> DatasetResponse:
        # 1. Validate project ID format and verify project exists
        project_obj_id = self._parse_object_id(project_id_str, "project")
        project_doc = await self.project_repo.get_by_id(project_obj_id)
        if not project_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found."
            )

        # 2. Check file size limit
        file_size = len(file_bytes)
        max_bytes = settings.MAX_DATASET_SIZE_MB * 1024 * 1024
        if file_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"Dataset file size ({round(file_size / (1024*1024), 2)} MB) exceeds maximum allowed limit ({settings.MAX_DATASET_SIZE_MB} MB)."
            )


        # 3. Validate extension
        ext = filename.split(".")[-1].lower() if "." in filename else ""
        if ext not in ["csv", "parquet"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format '.{ext}'. Only .csv and .parquet files are supported."
            )

        # Generate temporary MongoDB ObjectId for dataset
        temp_dataset_id = str(ObjectId())
        dataset_name = name.strip() if name and name.strip() else filename

        # 4. Save file using StorageService
        try:
            rel_storage_path = self.storage_service.save(
                file_bytes=file_bytes,
                project_id=project_id_str,
                dataset_id=temp_dataset_id,
                extension=ext,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="File storage failed."
            )

        now = datetime.now(timezone.utc)
        dataset_model = DatasetModel(
            _id=ObjectId(temp_dataset_id),
            project_id=project_obj_id,
            name=dataset_name,
            description=description,
            original_filename=filename,
            file_type=ext,
            file_size=file_size,
            storage_path=rel_storage_path,
            status="processing",
            created_at=now,
            updated_at=now,
        )

        created_doc = await self.dataset_repo.create(dataset_model.to_dict())
        dataset_obj_id = created_doc["_id"]

        # 5. Run Profiling & Validation
        try:
            absolute_file_path = self.storage_service.get_path(rel_storage_path)
            profile_data = self.profiler_service.profile_dataset(absolute_file_path, ext)

            update_payload = {
                "status": "ready",
                "row_count": profile_data["summary"]["row_count"],
                "column_count": profile_data["summary"]["column_count"],
                "profile": profile_data,
                "error_message": None,
                "updated_at": datetime.now(timezone.utc),
            }
            updated_doc = await self.dataset_repo.update(dataset_obj_id, update_payload)
            return self._to_response_schema(updated_doc)

        except Exception as exc:
            # Profiling failed -> mark dataset status as 'failed'
            error_msg = "Dataset validation or profiling failed. Check the dataset format."
            update_payload = {
                "status": "failed",
                "error_message": error_msg,
                "updated_at": datetime.now(timezone.utc),
            }
            failed_doc = await self.dataset_repo.update(dataset_obj_id, update_payload)
            return self._to_response_schema(failed_doc)

    async def get_dataset(self, dataset_id_str: str) -> DatasetResponse:
        obj_id = self._parse_object_id(dataset_id_str, "dataset")
        doc = await self.dataset_repo.get_by_id(obj_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset with ID '{dataset_id_str}' not found."
            )
        return self._to_response_schema(doc)

    async def get_dataset_profile(self, dataset_id_str: str) -> DatasetProfileResponse:
        obj_id = self._parse_object_id(dataset_id_str, "dataset")
        doc = await self.dataset_repo.get_by_id(obj_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset with ID '{dataset_id_str}' not found."
            )

        if doc.get("status") != "ready" or not doc.get("profile"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Profiling data unavailable for dataset '{dataset_id_str}' (Status: {doc.get('status')})."
            )

        profile = doc["profile"]
        return DatasetProfileResponse(
            dataset_id=str(doc["_id"]),
            summary=DatasetSummaryProfile(**profile["summary"]),
            columns=[ColumnProfile(**c) for c in profile["columns"]]
        )

    async def list_project_datasets(self, project_id_str: str, skip: int = 0, limit: int = 100) -> List[DatasetResponse]:
        project_obj_id = self._parse_object_id(project_id_str, "project")
        project_doc = await self.project_repo.get_by_id(project_obj_id)
        if not project_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found."
            )

        docs = await self.dataset_repo.list_by_project(project_obj_id, skip=skip, limit=limit)
        return [self._to_response_schema(doc) for doc in docs]

    async def update_dataset(self, dataset_id_str: str, payload: DatasetUpdate) -> DatasetResponse:
        obj_id = self._parse_object_id(dataset_id_str, "dataset")
        update_dict = payload.model_dump(exclude_unset=True)
        if not update_dict:
            return await self.get_dataset(dataset_id_str)

        update_dict["updated_at"] = datetime.now(timezone.utc)
        updated_doc = await self.dataset_repo.update(obj_id, update_dict)
        if not updated_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset with ID '{dataset_id_str}' not found."
            )
        return self._to_response_schema(updated_doc)

    async def delete_dataset(self, dataset_id_str: str) -> None:
        obj_id = self._parse_object_id(dataset_id_str, "dataset")
        doc = await self.dataset_repo.get_by_id(obj_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset with ID '{dataset_id_str}' not found."
            )

        storage_path = doc.get("storage_path")
        # Step 1 & 2: Attempt physical file removal first. If absent, treat as clean.
        if storage_path:
            self.storage_service.delete(storage_path)

        # Step 3: Delete MongoDB document record
        deleted = await self.dataset_repo.delete(obj_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete dataset record '{dataset_id_str}' from database."
            )
