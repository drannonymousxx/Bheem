from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from bson import ObjectId
from dataclasses import dataclass, field


@dataclass
class RegisteredModelEntity:
    project_id: ObjectId
    experiment_id: ObjectId
    name: str
    version: str
    description: Optional[str]
    problem_type: str
    model_type: str
    target_column: str
    feature_columns: List[str]
    metrics: Dict[str, Any]
    artifact_path: str
    file_size: int
    id: Optional[ObjectId] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        d = {
            "project_id": self.project_id,
            "experiment_id": self.experiment_id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "problem_type": self.problem_type,
            "model_type": self.model_type,
            "target_column": self.target_column,
            "feature_columns": self.feature_columns,
            "metrics": self.metrics,
            "artifact_path": self.artifact_path,
            "file_size": self.file_size,
            "created_at": self.created_at,
        }
        if self.id:
            d["_id"] = self.id
        return d
