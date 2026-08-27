from datetime import datetime, timezone
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from bson import ObjectId


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXING = "indexing"
    READY = "ready"
    FAILED = "failed"


@dataclass
class DocumentModel:
    project_id: ObjectId
    name: str
    original_filename: str
    file_type: str
    mime_type: str
    file_size: int
    storage_path: str
    description: Optional[str] = None
    status: str = DocumentStatus.UPLOADED.value
    error_message: Optional[str] = None
    page_count: int = 0
    character_count: int = 0
    word_count: int = 0
    chunk_count: int = 0
    embedding_model: Optional[str] = None
    embedding_dimension: Optional[int] = None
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
            "mime_type": self.mime_type,
            "file_size": self.file_size,
            "storage_path": self.storage_path,
            "status": self.status,
            "error_message": self.error_message,
            "page_count": self.page_count,
            "character_count": self.character_count,
            "word_count": self.word_count,
            "chunk_count": self.chunk_count,
            "embedding_model": self.embedding_model,
            "embedding_dimension": self.embedding_dimension,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "DocumentModel":
        return cls(
            _id=data.get("_id"),
            project_id=data["project_id"],
            name=data["name"],
            description=data.get("description"),
            original_filename=data["original_filename"],
            file_type=data["file_type"],
            mime_type=data.get("mime_type", "application/octet-stream"),
            file_size=data["file_size"],
            storage_path=data["storage_path"],
            status=data.get("status", DocumentStatus.UPLOADED.value),
            error_message=data.get("error_message"),
            page_count=data.get("page_count", 0),
            character_count=data.get("character_count", 0),
            word_count=data.get("word_count", 0),
            chunk_count=data.get("chunk_count", 0),
            embedding_model=data.get("embedding_model"),
            embedding_dimension=data.get("embedding_dimension"),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
            updated_at=data.get("updated_at") or datetime.now(timezone.utc),
        )
