from typing import List, Optional
from datetime import datetime, timezone
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase
from app.models.conversation import ConversationModel, MessageModel


class ConversationRepository:
    def __init__(self, db: AsyncDatabase):
        self.conversations_col = db["conversations"]
        self.messages_col = db["messages"]

    async def create_indexes(self) -> None:
        """Creates collection indexes for optimized conversation lookups."""
        await self.conversations_col.create_index("project_id")
        await self.conversations_col.create_index([("project_id", 1), ("updated_at", -1)])
        await self.messages_col.create_index("conversation_id")
        await self.messages_col.create_index("project_id")
        await self.messages_col.create_index([("conversation_id", 1), ("created_at", 1)])

    async def create_conversation(self, project_id: ObjectId, title: Optional[str] = None) -> dict:
        model = ConversationModel(project_id=project_id, title=title or "New RAG Chat")
        doc = model.to_dict()
        res = await self.conversations_col.insert_one(doc)
        doc["_id"] = res.inserted_id
        return doc

    async def get_conversation_by_id(self, conversation_id: ObjectId) -> Optional[dict]:
        return await self.conversations_col.find_one({"_id": conversation_id})

    async def list_conversations_by_project(self, project_id: ObjectId, limit: int = 50) -> List[dict]:
        cursor = self.conversations_col.find({"project_id": project_id}).sort("updated_at", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def add_message(
        self,
        conversation_id: ObjectId,
        project_id: ObjectId,
        role: str,
        content: str,
        citations: Optional[List[dict]] = None,
    ) -> dict:
        msg_model = MessageModel(
            conversation_id=conversation_id,
            project_id=project_id,
            role=role,
            content=content,
            citations=citations or [],
        )
        msg_doc = msg_model.to_dict()
        res = await self.messages_col.insert_one(msg_doc)
        msg_doc["_id"] = res.inserted_id

        # Update conversation updated_at timestamp
        await self.conversations_col.update_one(
            {"_id": conversation_id},
            {"$set": {"updated_at": datetime.now(timezone.utc)}}
        )
        return msg_doc

    async def list_messages_by_conversation(self, conversation_id: ObjectId, project_id: ObjectId, limit: int = 100) -> List[dict]:
        """Lists chat messages strictly enforcing project_id and conversation_id isolation."""
        cursor = self.messages_col.find({
            "conversation_id": conversation_id,
            "project_id": project_id,
        }).sort("created_at", 1).limit(limit)
        return await cursor.to_list(length=limit)
