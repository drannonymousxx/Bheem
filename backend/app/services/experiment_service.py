import io
import joblib
from datetime import datetime, timezone
from typing import List, Optional
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.models.experiment import ExperimentModel
from app.repositories.experiment_repository import ExperimentRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.dataset_repository import DatasetRepository
from app.services.ml_training_service import MLTrainingService
from app.services.storage_service import StorageService, LocalStorageService
from app.schemas.experiment import (
    ExperimentCreate,
    ExperimentUpdate,
    ExperimentResponse,
    PreprocessingConfig,
    ConfusionMatrixData,
)


class ExperimentService:
    def __init__(
        self,
        db: AsyncDatabase,
        ml_service: Optional[MLTrainingService] = None,
        storage_service: Optional[StorageService] = None
    ):
        self.db = db
        self.exp_repo = ExperimentRepository(db)
        self.project_repo = ProjectRepository(db)
        self.dataset_repo = DatasetRepository(db)
        self.storage_service = storage_service or LocalStorageService()
        self.ml_service = ml_service or MLTrainingService(storage_service=self.storage_service)


    @staticmethod
    def _parse_object_id(id_str: str, resource_name: str = "experiment") -> ObjectId:
        if not ObjectId.is_valid(id_str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid {resource_name} ID format: '{id_str}'"
            )
        return ObjectId(id_str)

    @staticmethod
    def _to_response_schema(doc: Optional[dict]) -> ExperimentResponse:
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Experiment record not found."
            )
        prep_cfg = doc.get("preprocessing_config") or {}
        cm_data = None
        if doc.get("confusion_matrix"):
            cm_data = ConfusionMatrixData(**doc["confusion_matrix"])

        return ExperimentResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            dataset_id=str(doc["dataset_id"]),
            name=doc["name"],
            description=doc.get("description"),
            problem_type=doc["problem_type"],
            target_column=doc["target_column"],
            feature_columns=doc.get("feature_columns", []),
            model_type=doc["model_type"],
            model_parameters=doc.get("model_parameters", {}),
            preprocessing_config=PreprocessingConfig(**prep_cfg),
            status=doc.get("status", "created"),
            error_message=doc.get("error_message"),
            metrics=doc.get("metrics"),
            confusion_matrix=cm_data,
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )


    async def create_experiment(self, project_id_str: str, payload: ExperimentCreate) -> ExperimentResponse:
        # 1. Validate Project existence
        proj_obj_id = self._parse_object_id(project_id_str, "project")
        proj_doc = await self.project_repo.get_by_id(proj_obj_id)
        if not proj_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found."
            )

        # 2. Validate Dataset existence and ownership
        dataset_obj_id = self._parse_object_id(payload.dataset_id, "dataset")
        dataset_doc = await self.dataset_repo.get_by_id(dataset_obj_id)
        if not dataset_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset with ID '{payload.dataset_id}' not found."
            )

        if dataset_doc["project_id"] != proj_obj_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Dataset does not belong to the specified project."
            )

        # 3. Validate Dataset ready status
        if dataset_doc.get("status") != "ready":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dataset '{payload.dataset_id}' is not ready for training (Status: {dataset_doc.get('status')})."
            )

        # 4. Target vs Feature validations
        if payload.target_column in payload.feature_columns:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Target column '{payload.target_column}' cannot be included in feature columns list."
            )

        prep_dict = payload.preprocessing_config.model_dump() if payload.preprocessing_config else {
            "test_size": 0.20,
            "random_state": 42,
            "averaging_strategy": "macro"
        }

        now = datetime.now(timezone.utc)
        exp_model = ExperimentModel(
            project_id=proj_obj_id,
            dataset_id=dataset_obj_id,
            name=payload.name.strip(),
            description=payload.description,
            problem_type=payload.problem_type.lower().strip(),
            target_column=payload.target_column,
            feature_columns=payload.feature_columns,
            model_type=payload.model_type.lower().strip(),
            model_parameters=payload.model_parameters,
            preprocessing_config=prep_dict,
            status="created",
            created_at=now,
            updated_at=now,
        )

        created_doc = await self.exp_repo.create(exp_model.to_dict())
        return self._to_response_schema(created_doc)

    async def run_experiment(self, experiment_id_str: str) -> ExperimentResponse:
        exp_obj_id = self._parse_object_id(experiment_id_str, "experiment")
        exp_doc = await self.exp_repo.get_by_id(exp_obj_id)
        if not exp_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Experiment with ID '{experiment_id_str}' not found."
            )

        # Fetch associated Dataset document
        dataset_doc = await self.dataset_repo.get_by_id(exp_doc["dataset_id"])
        if not dataset_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset '{exp_doc['dataset_id']}' for experiment not found."
            )

        if dataset_doc.get("status") != "ready":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dataset is not ready for training (Status: {dataset_doc.get('status')})."
            )

        # Set status to training
        await self.exp_repo.update(exp_obj_id, {"status": "training", "updated_at": datetime.now(timezone.utc)})

        try:
            metrics, cm_data, fitted_artifact = self.ml_service.train_and_evaluate(
                storage_path=dataset_doc["storage_path"],
                file_type=dataset_doc["file_type"],
                problem_type=exp_doc["problem_type"],
                target_column=exp_doc["target_column"],
                feature_columns=exp_doc["feature_columns"],
                model_type=exp_doc["model_type"],
                model_parameters=exp_doc.get("model_parameters", {}),
                preprocessing_config=exp_doc.get("preprocessing_config", {}),
            )

            # Serialize fitted artifact with joblib
            buffer = io.BytesIO()
            joblib.dump(fitted_artifact, buffer)
            file_bytes = buffer.getvalue()

            artifact_rel_path = self.storage_service.save_artifact(
                file_bytes=file_bytes,
                project_id=str(exp_doc["project_id"]),
                artifact_id=experiment_id_str,
                extension="joblib"
            )

            update_payload = {
                "status": "completed",
                "metrics": metrics,
                "confusion_matrix": cm_data,
                "artifact_path": artifact_rel_path,
                "error_message": None,
                "updated_at": datetime.now(timezone.utc),
            }
            completed_doc = await self.exp_repo.update(exp_obj_id, update_payload)
            return self._to_response_schema(completed_doc)


        except Exception as exc:
            # Training failed -> update status to 'failed' and record error
            error_msg = "Check the dataset and training configuration."
            update_payload = {
                "status": "failed",
                "error_message": f"ML Training failed: {error_msg}",
                "metrics": None,
                "confusion_matrix": None,
                "updated_at": datetime.now(timezone.utc),
            }
            failed_doc = await self.exp_repo.update(exp_obj_id, update_payload)
            return self._to_response_schema(failed_doc)

    async def get_experiment(self, experiment_id_str: str) -> ExperimentResponse:
        exp_obj_id = self._parse_object_id(experiment_id_str, "experiment")
        doc = await self.exp_repo.get_by_id(exp_obj_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Experiment with ID '{experiment_id_str}' not found."
            )
        return self._to_response_schema(doc)

    async def list_project_experiments(self, project_id_str: str, skip: int = 0, limit: int = 100) -> List[ExperimentResponse]:
        proj_obj_id = self._parse_object_id(project_id_str, "project")
        proj_doc = await self.project_repo.get_by_id(proj_obj_id)
        if not proj_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id_str}' not found."
            )

        docs = await self.exp_repo.list_by_project(proj_obj_id, skip=skip, limit=limit)
        return [self._to_response_schema(doc) for doc in docs]

    async def update_experiment(self, experiment_id_str: str, payload: ExperimentUpdate) -> ExperimentResponse:
        exp_obj_id = self._parse_object_id(experiment_id_str, "experiment")
        update_dict = payload.model_dump(exclude_unset=True)
        if not update_dict:
            return await self.get_experiment(experiment_id_str)

        update_dict["updated_at"] = datetime.now(timezone.utc)
        updated_doc = await self.exp_repo.update(exp_obj_id, update_dict)
        if not updated_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Experiment with ID '{experiment_id_str}' not found."
            )
        return self._to_response_schema(updated_doc)

    async def delete_experiment(self, experiment_id_str: str) -> None:
        exp_obj_id = self._parse_object_id(experiment_id_str, "experiment")
        deleted = await self.exp_repo.delete(exp_obj_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Experiment with ID '{experiment_id_str}' not found."
            )
