from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, Query, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase
from bson import ObjectId

from app.core.database import get_db
from app.core.config import settings
from app.schemas.project import StandardResponse
from app.schemas.document import DocumentResponse, DocumentChunkResponse, DocumentUpdate
from app.repositories.document_repository import DocumentRepository
from app.repositories.project_repository import ProjectRepository
from app.services.storage_service import LocalStorageService
from app.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter(tags=["Documents & Knowledge Base"])


def get_kb_service(db: AsyncDatabase = Depends(get_db)) -> KnowledgeBaseService:
    document_repo = DocumentRepository(db)
    project_repo = ProjectRepository(db)
    storage_service = LocalStorageService()
    return KnowledgeBaseService(document_repo=document_repo, project_repo=project_repo, storage_service=storage_service)


def serialize_doc(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "project_id": str(doc["project_id"]),
        "name": doc["name"],
        "description": doc.get("description"),
        "original_filename": doc["original_filename"],
        "file_type": doc["file_type"],
        "mime_type": doc.get("mime_type", "application/octet-stream"),
        "file_size": doc["file_size"],
        "status": doc["status"],
        "error_message": doc.get("error_message"),
        "page_count": doc.get("page_count", 0),
        "character_count": doc.get("character_count", 0),
        "word_count": doc.get("word_count", 0),
        "chunk_count": doc.get("chunk_count", 0),
        "embedding_model": doc.get("embedding_model"),
        "embedding_dimension": doc.get("embedding_dimension"),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


@router.post(
    "/projects/{project_id}/documents",
    response_model=StandardResponse[DocumentResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Upload and ingest document (PDF, DOCX, TXT, MD)",
)
async def upload_document(
    project_id: str,
    file: UploadFile = File(..., description="Document file (.pdf, .docx, .txt, .md)"),
    name: Optional[str] = Form(None, description="Optional document display name"),
    description: Optional[str] = Form(None, description="Optional document description"),
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    max_size = settings.MAX_DOCUMENT_SIZE_MB * 1024 * 1024
    file_bytes = await file.read(max_size + 1)
    if len(file_bytes) > max_size:
        raise HTTPException(status_code=413, detail="Document exceeds the upload size limit.")
    try:
        filename = file.filename or "document.txt"
        mime_type = file.content_type

        doc = await service.ingest_document(
            project_id_str=project_id,
            filename=filename,
            file_bytes=file_bytes,
            mime_type=mime_type,
            name=name,
            description=description,
        )
        return StandardResponse(
            data=serialize_doc(doc),
            message="Document ingested and indexed successfully"
        )
    except ValueError as val_err:
        err_msg = str(val_err)
        if "not found" in err_msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err_msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Document ingestion failed.")


@router.get(
    "/projects/{project_id}/documents",
    response_model=StandardResponse[List[DocumentResponse]],
    status_code=status.HTTP_200_OK,
    summary="List all knowledge base documents for a project",
)
async def list_project_documents(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    try:
        p_oid = ObjectId(project_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

    docs = await service.document_repo.list_by_project(p_oid, skip=skip, limit=limit)
    serialized = [serialize_doc(d) for d in docs]
    return StandardResponse(
        data=serialized,
        message="Project documents retrieved successfully"
    )


@router.get(
    "/documents/{document_id}",
    response_model=StandardResponse[DocumentResponse],
    status_code=status.HTTP_200_OK,
    summary="Get document details by ID",
)
async def get_document(
    document_id: str,
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    try:
        d_oid = ObjectId(document_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid document ID format.")

    doc = await service.document_repo.get_by_id(d_oid)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Document '{document_id}' not found.")

    return StandardResponse(
        data=serialize_doc(doc),
        message="Document details retrieved successfully"
    )


@router.get(
    "/documents/{document_id}/chunks",
    response_model=StandardResponse[List[DocumentChunkResponse]],
    status_code=status.HTTP_200_OK,
    summary="Inspect chunks and metadata for a document",
)
async def get_document_chunks(
    document_id: str,
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    try:
        chunks = await service.get_document_chunks(document_id)
        chunk_responses = [
            DocumentChunkResponse(
                chunk_id=c.chunk_id,
                document_id=c.document_id,
                project_id=c.project_id,
                chunk_index=c.chunk_index,
                text=c.text,
                page_number=c.page_number,
                section=c.section,
                character_start=c.character_start,
                character_end=c.character_end,
                embedding_model=c.embedding_model,
            )
            for c in chunks
        ]
        return StandardResponse(
            data=chunk_responses,
            message="Document chunks retrieved successfully"
        )
    except ValueError as val_err:
        err_msg = str(val_err)
        if "not found" in err_msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=err_msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)


@router.patch(
    "/documents/{document_id}",
    response_model=StandardResponse[DocumentResponse],
    status_code=status.HTTP_200_OK,
    summary="Update document name or description",
)
async def update_document(
    document_id: str,
    payload: DocumentUpdate,
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    try:
        d_oid = ObjectId(document_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid document ID format.")

    update_dict = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No valid update fields provided.")

    updated = await service.document_repo.update(d_oid, update_dict)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Document '{document_id}' not found.")

    return StandardResponse(
        data=serialize_doc(updated),
        message="Document updated successfully"
    )


@router.delete(
    "/documents/{document_id}",
    response_model=StandardResponse[dict],
    status_code=status.HTTP_200_OK,
    summary="Delete document metadata, physical file, and vector index points",
)
async def delete_document(
    document_id: str,
    service: KnowledgeBaseService = Depends(get_kb_service),
):
    deleted = await service.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Document '{document_id}' not found.")

    return StandardResponse(
        data={"id": document_id},
        message="Document and associated vectors deleted successfully"
    )
