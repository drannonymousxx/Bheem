from typing import Optional
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from app.core.config import settings


class DatabaseManager:
    client: Optional[AsyncMongoClient] = None
    db: Optional[AsyncDatabase] = None


db_manager = DatabaseManager()


async def connect_to_mongo(db_name: Optional[str] = None) -> None:
    """Initialize MongoDB connection and create initial indexes."""
    target_db_name = db_name or settings.MONGODB_DATABASE
    db_manager.client = AsyncMongoClient(settings.MONGODB_URI)
    
    # Ping database to verify connectivity
    await db_manager.client.admin.command("ping")
    
    db_manager.db = db_manager.client[target_db_name]
    
    # Create indexes on collections
    await db_manager.db["projects"].create_index("created_at")


async def close_mongo_connection() -> None:
    """Close MongoDB connection pool."""
    if db_manager.client is not None:
        await db_manager.client.close()
        db_manager.client = None
        db_manager.db = None


async def get_db() -> AsyncDatabase:
    """FastAPI dependency to retrieve active MongoDB database instance."""
    if db_manager.db is None:
        raise RuntimeError("Database connection is not initialized.")
    return db_manager.db
