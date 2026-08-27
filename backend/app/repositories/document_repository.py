from typing import List, Optional
from datetime import datetime, timezone
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase
from pymongo import ReturnDocument


class DocumentRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["documents"]

    async def create_indexes(self) -> None:
        """Create initial collection indexes for optimized document lookups."""
        await self.collection.create_index("project_id")
        await self.collection.create_index("created_at")
        await self.collection.create_index("status")
        await self.collection.create_index([("project_id", 1), ("created_at", -1)])

    async def create(self, doc: dict) -> dict:
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_by_id(self, document_id: ObjectId) -> Optional[dict]:
        return await self.collection.find_one({"_id": document_id})

    async def list_by_project(self, project_id: ObjectId, skip: int = 0, limit: int = 100) -> List[dict]:
        cursor = self.collection.find({"project_id": project_id}).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def update(self, document_id: ObjectId, update_data: dict) -> Optional[dict]:
        update_data["updated_at"] = datetime.now(timezone.utc)
        return await self.collection.find_one_and_update(
            {"_id": document_id},
            {"$set": update_data},
            return_document=ReturnDocument.AFTER
        )

    async def update_status(self, document_id: ObjectId, status: str, error_message: Optional[str] = None) -> Optional[dict]:
        update_fields = {
            "status": status,
            "error_message": error_message,
            "updated_at": datetime.now(timezone.utc),
        }
        return await self.collection.find_one_and_update(
            {"_id": document_id},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER
        )

    async def delete(self, document_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": document_id})
        return result.deleted_count > 0
