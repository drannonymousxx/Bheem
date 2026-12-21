from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase
from bson import ObjectId

from app.core.config import settings
from app.core.database import get_db
from app.schemas.project import StandardResponse
from app.schemas.rag import (
    SearchQuery,
    RetrievalResult,
    RAGAnswer,
    ChatRequest,
    ChatResponse,
    ChatMessage,
    RAGHealthResponse,
)
from app.repositories.document_repository import DocumentRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.conversation_repository import ConversationRepository
from app.services.storage_service import LocalStorageService
from app.services.rag_service import RAGService
from app.services.llm.factory import LLMFactory

router = APIRouter(tags=["Hybrid RAG & Conversations"])


def get_rag_service(db: AsyncDatabase = Depends(get_db)) -> RAGService:
    document_repo = DocumentRepository(db)
    project_repo = ProjectRepository(db)
    storage_service = LocalStorageService()
    return RAGService(document_repo=document_repo, project_repo=project_repo, storage_service=storage_service)


def get_conv_repo(db: AsyncDatabase = Depends(get_db)) -> ConversationRepository:
    return ConversationRepository(db)


def serialize_msg(msg: dict) -> ChatMessage:
    return ChatMessage(
        id=str(msg["_id"]),
        conversation_id=str(msg["conversation_id"]),
        project_id=str(msg["project_id"]),
        role=msg["role"],
        content=msg["content"],
        citations=msg.get("citations", []),
        created_at=msg.get("created_at"),
    )


@router.post(
    "/projects/{project_id}/rag/search",
    response_model=StandardResponse[RetrievalResult],
    status_code=status.HTTP_200_OK,
    summary="Execute hybrid BM25 + Qdrant dense vector search (No LLM call)",
)
async def search_rag(
    project_id: str,
    payload: SearchQuery,
    service: RAGService = Depends(get_rag_service),
):
    try:
        res = await service.search(
            project_id_str=project_id,
            query=payload.query,
            document_ids=payload.document_ids,
            top_k=payload.top_k,
            min_score=payload.min_score,
        )
        return StandardResponse(data=res, message="RAG hybrid search completed successfully")
    except ValueError as val_err:
        err_msg = str(val_err)
        if "not found" in err_msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err_msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="RAG search failed.")


@router.post(
    "/projects/{project_id}/rag/ask",
    response_model=StandardResponse[ChatResponse],
    status_code=status.HTTP_200_OK,
    summary="Full RAG answer generation with grounded citations and conversation thread logging",
)
async def ask_rag(
    project_id: str,
    payload: ChatRequest,
    service: RAGService = Depends(get_rag_service),
    conv_repo: ConversationRepository = Depends(get_conv_repo),
):
    try:
        p_oid = ObjectId(project_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

    # 1. Resolve or Create Conversation Thread
    if payload.conversation_id:
        try:
            c_oid = ObjectId(payload.conversation_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid conversation ID format.")
        
        conv = await conv_repo.get_conversation_by_id(c_oid)
        if not conv or str(conv["project_id"]) != project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation thread not found for this project.")
    else:
        title = payload.query[:40] + ("..." if len(payload.query) > 40 else "")
        conv = await conv_repo.create_conversation(project_id=p_oid, title=title)
        c_oid = conv["_id"]

    conv_id_str = str(c_oid)

    # 2. Add User Message
    user_msg_doc = await conv_repo.add_message(
        conversation_id=c_oid,
        project_id=p_oid,
        role="user",
        content=payload.query,
    )

    # 3. Execute RAG Pipeline
    try:
        rag_answer: RAGAnswer = await service.ask(
            project_id_str=project_id,
            query=payload.query,
            document_ids=payload.document_ids,
        )
    except RuntimeError as run_err:
        # LLM Provider configuration/connectivity issue
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Answer generation unavailable. Check the server LLM configuration.")
    except ValueError as val_err:
        err_msg = str(val_err)
        if "not found" in err_msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err_msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)

    # 4. Add Assistant Message to Thread
    citations_data = [c.model_dump() for c in rag_answer.citations]
    asst_msg_doc = await conv_repo.add_message(
        conversation_id=c_oid,
        project_id=p_oid,
        role="assistant",
        content=rag_answer.answer,
        citations=citations_data,
    )

    summary = {
        "dense_count": rag_answer.retrieval.dense_count,
        "sparse_count": rag_answer.retrieval.sparse_count,
        "fused_count": rag_answer.retrieval.fused_count,
        "context_count": len(rag_answer.retrieval.chunks),
        "is_sufficient": rag_answer.is_sufficient,
    }

    return StandardResponse(
        data=ChatResponse(
            conversation_id=conv_id_str,
            user_message=serialize_msg(user_msg_doc),
            assistant_message=serialize_msg(asst_msg_doc),
            retrieval_summary=summary,
        ),
        message="RAG answer generated and conversation recorded successfully"
    )


@router.get(
    "/projects/{project_id}/rag/health",
    response_model=StandardResponse[RAGHealthResponse],
    status_code=status.HTTP_200_OK,
    summary="Check connection health for MongoDB, Qdrant, Embedding, and LLM Provider",
)
async def get_rag_health(
    project_id: str,
    db: AsyncDatabase = Depends(get_db),
    service: RAGService = Depends(get_rag_service),
):
    mongo_status = "healthy"
    try:
        await db.client.admin.command("ping")
    except Exception:
        mongo_status = "unreachable"

    qdrant_status = "healthy" if service.vector_store.ping() else "unreachable"

    llm_prov = settings.LLM_PROVIDER
    llm_model = settings.LLM_MODEL

    overall = "healthy" if (mongo_status == "healthy" and qdrant_status == "healthy") else "degraded"

    return StandardResponse(
        data=RAGHealthResponse(
            status=overall,
            mongodb=mongo_status,
            qdrant=qdrant_status,
            embedding=f"healthy ({settings.EMBEDDING_MODEL})",
            llm_provider=llm_prov,
            llm_model=llm_model,
        ),
        message="RAG component health status retrieved successfully"
    )


@router.post(
    "/projects/{project_id}/conversations",
    response_model=StandardResponse[dict],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation thread for a project",
)
async def create_conversation(
    project_id: str,
    title: Optional[str] = Query(None),
    conv_repo: ConversationRepository = Depends(get_conv_repo),
):
    try:
        p_oid = ObjectId(project_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

    conv = await conv_repo.create_conversation(p_oid, title)
    return StandardResponse(
        data={
            "id": str(conv["_id"]),
            "project_id": str(conv["project_id"]),
            "title": conv["title"],
            "created_at": conv["created_at"],
            "updated_at": conv["updated_at"],
        },
        message="Conversation thread created successfully"
    )


@router.get(
    "/projects/{project_id}/conversations",
    response_model=StandardResponse[List[dict]],
    status_code=status.HTTP_200_OK,
    summary="List all conversation threads for a project",
)
async def list_conversations(
    project_id: str,
    conv_repo: ConversationRepository = Depends(get_conv_repo),
):
    try:
        p_oid = ObjectId(project_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

    convs = await conv_repo.list_conversations_by_project(p_oid)
    data = [
        {
            "id": str(c["_id"]),
            "project_id": str(c["project_id"]),
            "title": c["title"],
            "created_at": c["created_at"],
            "updated_at": c["updated_at"],
        }
        for c in convs
    ]
    return StandardResponse(data=data, message="Project conversations retrieved successfully")


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=StandardResponse[List[ChatMessage]],
    status_code=status.HTTP_200_OK,
    summary="Get chat history messages for a conversation thread",
)
async def list_messages(
    conversation_id: str,
    project_id: str = Query(..., description="Project ID validation"),
    conv_repo: ConversationRepository = Depends(get_conv_repo),
):
    try:
        c_oid = ObjectId(conversation_id)
        p_oid = ObjectId(project_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format.")

    msgs = await conv_repo.list_messages_by_conversation(c_oid, p_oid)
    serialized = [serialize_msg(m) for m in msgs]
    return StandardResponse(data=serialized, message="Conversation messages retrieved successfully")
