from typing import List, Optional
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase
from pymongo import ReturnDocument


class DatasetRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["datasets"]

    async def create(self, doc: dict) -> dict:
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_by_id(self, dataset_id: ObjectId) -> Optional[dict]:
        return await self.collection.find_one({"_id": dataset_id})

    async def list_by_project(self, project_id: ObjectId, skip: int = 0, limit: int = 100) -> List[dict]:
        cursor = self.collection.find({"project_id": project_id}).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def update(self, dataset_id: ObjectId, update_data: dict) -> Optional[dict]:
        return await self.collection.find_one_and_update(
            {"_id": dataset_id},
            {"$set": update_data},
            return_document=ReturnDocument.AFTER
        )

    async def delete(self, dataset_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": dataset_id})
        return result.deleted_count > 0
