from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from bson import ObjectId


@dataclass
class DatasetModel:
    project_id: ObjectId
    name: str
    original_filename: str
    file_type: str
    file_size: int
    storage_path: str
    description: Optional[str] = None
    status: str = "uploaded"  # uploaded, processing, ready, failed
    error_message: Optional[str] = None
    row_count: int = 0
    column_count: int = 0
    profile: Optional[Dict[str, Any]] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _id: Optional[ObjectId] = None

    def to_dict(self) -> dict:
        data = {
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "original_filename": self.original_filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "storage_path": self.storage_path,
            "status": self.status,
            "error_message": self.error_message,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "profile": self.profile,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "DatasetModel":
        return cls(
            _id=data.get("_id"),
            project_id=data["project_id"],
            name=data["name"],
            description=data.get("description"),
            original_filename=data["original_filename"],
            file_type=data["file_type"],
            file_size=data["file_size"],
            storage_path=data["storage_path"],
            status=data.get("status", "uploaded"),
            error_message=data.get("error_message"),
            row_count=data.get("row_count", 0),
            column_count=data.get("column_count", 0),
            profile=data.get("profile"),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
            updated_at=data.get("updated_at") or datetime.now(timezone.utc),
        )
