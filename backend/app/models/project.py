from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass, field
from bson import ObjectId


@dataclass
class ProjectModel:
    name: str
    description: Optional[str] = None
    user_id: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _id: Optional[ObjectId] = None

    def to_dict(self) -> dict:
        data = {
            "name": self.name,
            "description": self.description,
            "user_id": self.user_id,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ProjectModel":
        return cls(
            _id=data.get("_id"),
            name=data["name"],
            description=data.get("description"),
            user_id=data.get("user_id"),
            tags=data.get("tags", []),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
            updated_at=data.get("updated_at") or datetime.now(timezone.utc),
        )
