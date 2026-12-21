import logging
from typing import List, Optional, Dict, Any, Tuple
from bson import ObjectId

from app.core.config import settings
from app.models.document import DocumentModel, DocumentStatus
from app.repositories.document_repository import DocumentRepository
from app.repositories.project_repository import ProjectRepository
from app.services.storage_service import StorageService
from app.services.document_extractors.factory import ExtractorFactory
from app.services.chunking_service import ChunkingService, ChunkData
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import QdrantVectorStore

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    def __init__(
        self,
        document_repo: DocumentRepository,
        project_repo: ProjectRepository,
        storage_service: StorageService,
        vector_store: Optional[QdrantVectorStore] = None,
        chunking_service: Optional[ChunkingService] = None,
    ):
        self.document_repo = document_repo
        self.project_repo = project_repo
        self.storage_service = storage_service
        self.vector_store = vector_store or QdrantVectorStore()
        self.chunking_service = chunking_service or ChunkingService()

    async def ingest_document(
        self,
        project_id_str: str,
        filename: str,
        file_bytes: bytes,
        mime_type: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> dict:
        """Complete, deterministic document ingestion pipeline with compensating cleanup on failure."""
        # 1. Project Validation
        try:
            p_oid = ObjectId(project_id_str)
        except Exception:
            raise ValueError("Invalid project ID format.")

        project = await self.project_repo.get_by_id(p_oid)
        if not project:
            raise ValueError(f"Project '{project_id_str}' not found.")

        # 2. File Size & Content Validation
        max_bytes = settings.MAX_DOCUMENT_SIZE_MB * 1024 * 1024
        if len(file_bytes) > max_bytes:
            raise ValueError(f"Document size ({len(file_bytes)} bytes) exceeds maximum limit of {settings.MAX_DOCUMENT_SIZE_MB} MB.")

        extractor = ExtractorFactory.get_extractor(filename, file_bytes, mime_type)

        doc_name = name.strip() if (name and name.strip()) else filename
        ext = filename.split(".")[-1].lower() if "." in filename else "txt"
        doc_id_oid = ObjectId()
        doc_id_str = str(doc_id_oid)

        # 3. File Storage
        storage_path = self.storage_service.save_document(
            file_bytes=file_bytes,
            project_id=project_id_str,
            document_id=doc_id_str,
            extension=ext,
        )

        # 4. MongoDB Record Creation (UPLOADED)
        doc_model = DocumentModel(
            _id=doc_id_oid,
            project_id=p_oid,
            name=doc_name,
            original_filename=filename,
            file_type=ext,
            mime_type=mime_type or "application/octet-stream",
            file_size=len(file_bytes),
            storage_path=storage_path,
            description=description,
            status=DocumentStatus.UPLOADED.value,
        )
        created_doc = await self.document_repo.create(doc_model.to_dict())

        # Begin Processing Pipeline
        try:
            # 5. Transition to PROCESSING
            await self.document_repo.update_status(doc_id_oid, DocumentStatus.PROCESSING.value)

            # 6. Text Extraction
            extracted_doc = extractor.extract(file_bytes)
            if not extracted_doc.full_text.strip():
                raise ValueError("Document contains no readable text content.")

            # 7. Deterministic Chunking
            embedding_svc = EmbeddingService.get_instance()
            chunks = self.chunking_service.chunk_document(
                extracted_doc=extracted_doc,
                document_id=doc_id_str,
                project_id=project_id_str,
                embedding_model=embedding_svc.model_name,
            )

            if not chunks:
                raise ValueError("No valid text chunks could be generated from document content.")

            # 8. Embedding Generation
            chunk_texts = [c.text for c in chunks]
            vectors = embedding_svc.embed_texts(chunk_texts)

            # 9. Transition to INDEXING
            await self.document_repo.update_status(doc_id_oid, DocumentStatus.INDEXING.value)

            # 10. Qdrant Vector Store Upsert
            self.vector_store.upsert_chunks(chunks, vectors)

            # 11. Final Status Transition to READY
            update_data = {
                "status": DocumentStatus.READY.value,
                "error_message": None,
                "page_count": extracted_doc.page_count,
                "character_count": extracted_doc.character_count,
                "word_count": extracted_doc.word_count,
                "chunk_count": len(chunks),
                "embedding_model": embedding_svc.model_name,
                "embedding_dimension": embedding_svc.dimension,
            }
            updated_doc = await self.document_repo.update(doc_id_oid, update_data)
            return updated_doc

        except Exception as exc:
            sanitized_error = "Check the document format and indexing service."
            logger.error("Document ingestion failed for %s (%s).", doc_id_str, type(exc).__name__)

            # Compensating Operations
            await self.document_repo.update_status(
                doc_id_oid,
                DocumentStatus.FAILED.value,
                error_message=sanitized_error
            )
            # Remove partial Qdrant points
            self.vector_store.delete_document_points(project_id_str, doc_id_str)
            
            raise ValueError(f"Document ingestion failed: {sanitized_error}")

    async def get_document_chunks(self, document_id_str: str) -> List[ChunkData]:
        """Retrieves and reconstructs chunk data for inspection using Qdrant and Extracted Text."""
        try:
            d_oid = ObjectId(document_id_str)
        except Exception:
            raise ValueError("Invalid document ID format.")

        doc = await self.document_repo.get_by_id(d_oid)
        if not doc or doc.get("status") != DocumentStatus.READY.value:
            raise ValueError("Document not found or not in READY state.")

        project_id_str = str(doc["project_id"])
        storage_path = doc["storage_path"]
        
        # Read file and re-extract/chunk to produce ordered ChunkData
        abs_path = self.storage_service.get_path(storage_path)
        with open(abs_path, "rb") as f:
            file_bytes = f.read()

        extractor = ExtractorFactory.get_extractor(doc["original_filename"], file_bytes, doc.get("mime_type"))
        extracted_doc = extractor.extract(file_bytes)
        
        chunks = self.chunking_service.chunk_document(
            extracted_doc=extracted_doc,
            document_id=document_id_str,
            project_id=project_id_str,
            embedding_model=doc.get("embedding_model"),
        )
        return chunks

    async def delete_document(self, document_id_str: str) -> bool:
        """Complete cleanup of Qdrant vector points, local file storage, and MongoDB document record."""
        try:
            d_oid = ObjectId(document_id_str)
        except Exception:
            raise ValueError("Invalid document ID format.")

        doc = await self.document_repo.get_by_id(d_oid)
        if not doc:
            return False

        project_id_str = str(doc["project_id"])

        # 1. Qdrant vector points deletion
        self.vector_store.delete_document_points(project_id_str, document_id_str)

        # 2. Local storage file deletion
        if doc.get("storage_path"):
            self.storage_service.delete(doc["storage_path"])

        # 3. MongoDB metadata record deletion
        return await self.document_repo.delete(d_oid)
