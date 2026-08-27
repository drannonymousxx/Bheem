from typing import List, Optional
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase


class EvaluationRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["evaluations"]

    async def create(self, doc: dict) -> dict:
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_by_id(self, eval_id: ObjectId) -> Optional[dict]:
        return await self.collection.find_one({"_id": eval_id})

    async def list_by_project(self, project_id: ObjectId, skip: int = 0, limit: int = 100) -> List[dict]:
        cursor = self.collection.find({"project_id": project_id}).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def delete(self, eval_id: ObjectId) -> bool:
        res = await self.collection.delete_one({"_id": eval_id})
        return res.deleted_count > 0
