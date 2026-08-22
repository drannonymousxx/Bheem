from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from bson import ObjectId


@dataclass
class ExperimentModel:
    project_id: ObjectId
    dataset_id: ObjectId
    name: str
    problem_type: str  # classification, regression
    target_column: str
    feature_columns: List[str]
    model_type: str
    model_parameters: Dict[str, Any] = field(default_factory=dict)
    preprocessing_config: Dict[str, Any] = field(default_factory=lambda: {
        "test_size": 0.20,
        "random_state": 42,
        "averaging_strategy": "macro"
    })
    description: Optional[str] = None
    status: str = "created"  # created, training, completed, failed
    error_message: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    confusion_matrix: Optional[Dict[str, Any]] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _id: Optional[ObjectId] = None

    def to_dict(self) -> dict:
        data = {
            "project_id": self.project_id,
            "dataset_id": self.dataset_id,
            "name": self.name,
            "description": self.description,
            "problem_type": self.problem_type,
            "target_column": self.target_column,
            "feature_columns": self.feature_columns,
            "model_type": self.model_type,
            "model_parameters": self.model_parameters,
            "preprocessing_config": self.preprocessing_config,
            "status": self.status,
            "error_message": self.error_message,
            "metrics": self.metrics,
            "confusion_matrix": self.confusion_matrix,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ExperimentModel":
        return cls(
            _id=data.get("_id"),
            project_id=data["project_id"],
            dataset_id=data["dataset_id"],
            name=data["name"],
            description=data.get("description"),
            problem_type=data["problem_type"],
            target_column=data["target_column"],
            feature_columns=data.get("feature_columns", []),
            model_type=data["model_type"],
            model_parameters=data.get("model_parameters", {}),
            preprocessing_config=data.get("preprocessing_config", {
                "test_size": 0.20,
                "random_state": 42,
                "averaging_strategy": "macro"
            }),
            status=data.get("status", "created"),
            error_message=data.get("error_message"),
            metrics=data.get("metrics"),
            confusion_matrix=data.get("confusion_matrix"),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
            updated_at=data.get("updated_at") or datetime.now(timezone.utc),
        )
