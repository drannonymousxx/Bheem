import io
import joblib
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple, Optional
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.models.model_registry import RegisteredModelEntity
from app.repositories.model_repository import ModelRepository
from app.repositories.experiment_repository import ExperimentRepository
from app.repositories.project_repository import ProjectRepository
from app.services.storage_service import StorageService, LocalStorageService
from app.schemas.model_registry import (
    ModelRegisterRequest,
    ModelPredictRequest,
    ModelPredictResponse,
    RegisteredModelResponse,
)


class ModelRegistryService:
    def __init__(self, db: AsyncDatabase, storage_service: Optional[StorageService] = None):
        self.db = db
        self.model_repo = ModelRepository(db)
        self.exp_repo = ExperimentRepository(db)
        self.project_repo = ProjectRepository(db)
        self.storage_service = storage_service or LocalStorageService()

    async def register_model(self, project_id_str: str, payload: ModelRegisterRequest) -> RegisteredModelResponse:
        if not ObjectId.is_valid(project_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")
        if not ObjectId.is_valid(payload.experiment_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid experiment ID format.")

        p_oid = ObjectId(project_id_str)
        exp_oid = ObjectId(payload.experiment_id)

        project = await self.project_repo.get_by_id(p_oid)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Project '{project_id_str}' not found.")

        exp_doc = await self.exp_repo.get_by_id(exp_oid)
        if not exp_doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment '{payload.experiment_id}' not found.")

        if exp_doc["project_id"] != p_oid:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Experiment does not belong to specified project.")

        if exp_doc.get("status") != "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only completed experiments with a fitted model can be registered (Status: {exp_doc.get('status')})."
            )

        artifact_rel_path = exp_doc.get("artifact_path")
        if not artifact_rel_path or not self.storage_service.exists(artifact_rel_path):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Fitted model artifact file is missing from storage."
            )

        abs_artifact_path = self.storage_service.get_path(artifact_rel_path)
        file_size = abs_artifact_path.stat().st_size

        # Versioning: count existing models with same name in project
        existing_count = await self.model_repo.count_by_name_in_project(p_oid, payload.name.strip())
        version_str = f"v1.{existing_count}"

        now = datetime.now(timezone.utc)
        entity = RegisteredModelEntity(
            project_id=p_oid,
            experiment_id=exp_oid,
            name=payload.name.strip(),
            version=version_str,
            description=payload.description,
            problem_type=exp_doc["problem_type"],
            model_type=exp_doc["model_type"],
            target_column=exp_doc["target_column"],
            feature_columns=exp_doc.get("feature_columns", []),
            metrics=exp_doc.get("metrics") or {},
            artifact_path=artifact_rel_path,
            file_size=file_size,
            created_at=now,
        )

        doc = await self.model_repo.create(entity.to_dict())
        return RegisteredModelResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            experiment_id=str(doc["experiment_id"]),
            name=doc["name"],
            version=doc["version"],
            description=doc.get("description"),
            problem_type=doc["problem_type"],
            model_type=doc["model_type"],
            target_column=doc["target_column"],
            feature_columns=doc["feature_columns"],
            metrics=doc["metrics"],
            artifact_path=doc["artifact_path"],
            file_size=doc["file_size"],
            created_at=doc["created_at"],
        )

    async def list_project_models(self, project_id_str: str, skip: int = 0, limit: int = 100) -> List[RegisteredModelResponse]:
        if not ObjectId.is_valid(project_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

        p_oid = ObjectId(project_id_str)
        project = await self.project_repo.get_by_id(p_oid)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Project '{project_id_str}' not found.")

        docs = await self.model_repo.list_by_project(p_oid, skip=skip, limit=limit)
        return [
            RegisteredModelResponse(
                id=str(d["_id"]),
                project_id=str(d["project_id"]),
                experiment_id=str(d["experiment_id"]),
                name=d["name"],
                version=d["version"],
                description=d.get("description"),
                problem_type=d["problem_type"],
                model_type=d["model_type"],
                target_column=d["target_column"],
                feature_columns=d["feature_columns"],
                metrics=d["metrics"],
                artifact_path=d["artifact_path"],
                file_size=d["file_size"],
                created_at=d["created_at"],
            )
            for d in docs
        ]

    async def get_model(self, model_id_str: str) -> RegisteredModelResponse:
        if not ObjectId.is_valid(model_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid model ID format.")

        doc = await self.model_repo.get_by_id(ObjectId(model_id_str))
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Registered model '{model_id_str}' not found.")

        return RegisteredModelResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            experiment_id=str(doc["experiment_id"]),
            name=doc["name"],
            version=doc["version"],
            description=doc.get("description"),
            problem_type=doc["problem_type"],
            model_type=doc["model_type"],
            target_column=doc["target_column"],
            feature_columns=doc["feature_columns"],
            metrics=doc["metrics"],
            artifact_path=doc["artifact_path"],
            file_size=doc["file_size"],
            created_at=doc["created_at"],
        )

    async def get_artifact_file(self, model_id_str: str) -> Tuple[Any, str]:
        model = await self.get_model(model_id_str)
        if not self.storage_service.exists(model.artifact_path):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model artifact binary file missing from storage.")

        abs_path = self.storage_service.get_path(model.artifact_path)
        filename = f"{model.name.replace(' ', '_')}_{model.version}.joblib"
        return abs_path, filename

    async def predict(self, model_id_str: str, payload: ModelPredictRequest) -> ModelPredictResponse:
        model_doc = await self.get_model(model_id_str)
        artifact_path = model_doc.artifact_path

        if not self.storage_service.exists(artifact_path):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model artifact binary file missing from storage.")

        abs_path = self.storage_service.get_path(artifact_path)

        # Deserialize the Bheem-generated artifact from trusted local storage.
        try:
            fitted_artifact = joblib.load(abs_path)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to load model binary.")

        preprocessor = fitted_artifact["preprocessor"]
        model = fitted_artifact["model"]
        feature_columns = fitted_artifact["feature_columns"]
        p_type = fitted_artifact["problem_type"]

        # Validate input features
        input_df = pd.DataFrame(payload.inputs)
        missing_features = [f for f in feature_columns if f not in input_df.columns]
        if missing_features:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing required feature columns in prediction payload: {missing_features}"
            )

        X_input = input_df[feature_columns]

        # Transform inputs with training preprocessor
        try:
            X_proc = preprocessor.transform(X_input)
            raw_preds = model.predict(X_proc)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Feature transformation or prediction failed."
            )

        # Convert predictions to serializable Python types
        preds_list = []
        for p in raw_preds:
            if isinstance(p, (np.integer, int)):
                preds_list.append(int(p))
            elif isinstance(p, (np.floating, float)):
                preds_list.append(float(np.round(p, 6)))
            else:
                preds_list.append(str(p))

        probs_list = None
        if p_type == "classification" and hasattr(model, "predict_proba"):
            try:
                raw_probs = model.predict_proba(X_proc)
                probs_list = [[float(np.round(val, 6)) for val in row] for row in raw_probs]
            except Exception:
                probs_list = None

        return ModelPredictResponse(
            model_id=model_doc.id,
            model_name=model_doc.name,
            version=model_doc.version,
            problem_type=p_type,
            predictions=preds_list,
            probabilities=probs_list,
        )
