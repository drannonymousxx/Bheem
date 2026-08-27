from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase
from app.core.database import get_db

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Basic API Health Check")
async def health_check():
    return {
        "status": "ok",
        "service": "bheem-backend",
        "version": "1.0.0"
    }


@router.get("/health/db", summary="MongoDB Connection Health Check")
async def db_health_check(db: AsyncDatabase = Depends(get_db)):
    try:
        # Ping MongoDB database
        await db.client.admin.command("ping")
        return {
            "status": "healthy",
            "database": db.name
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"MongoDB database connection failed: {str(exc)}"
        )


@router.get("/health/vector-db", summary="Qdrant Vector Database Health Check")
async def vector_db_health_check():
    from app.services.vector_store import QdrantVectorStore
    try:
        store = QdrantVectorStore()
        is_alive = store.ping()
        if not is_alive:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Qdrant vector database ping failed."
            )
        return {
            "status": "healthy",
            "service": "qdrant"
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Vector database health check failed: {str(exc)}"
        )

