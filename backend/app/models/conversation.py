from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from bson import ObjectId


@dataclass
class MessageModel:
    conversation_id: ObjectId
    project_id: ObjectId
    role: str  # "user" | "assistant"
    content: str
    citations: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _id: Optional[ObjectId] = None

    def to_dict(self) -> dict:
        data = {
            "conversation_id": self.conversation_id,
            "project_id": self.project_id,
            "role": self.role,
            "content": self.content,
            "citations": self.citations,
            "created_at": self.created_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "MessageModel":
        return cls(
            _id=data.get("_id"),
            conversation_id=data["conversation_id"],
            project_id=data["project_id"],
            role=data["role"],
            content=data["content"],
            citations=data.get("citations", []),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
        )


@dataclass
class ConversationModel:
    project_id: ObjectId
    title: str = "New RAG Chat"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _id: Optional[ObjectId] = None

    def to_dict(self) -> dict:
        data = {
            "project_id": self.project_id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self._id:
            data["_id"] = self._id
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ConversationModel":
        return cls(
            _id=data.get("_id"),
            project_id=data["project_id"],
            title=data.get("title", "New RAG Chat"),
            created_at=data.get("created_at") or datetime.now(timezone.utc),
            updated_at=data.get("updated_at") or datetime.now(timezone.utc),
        )
