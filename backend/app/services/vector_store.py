import uuid
import logging
from typing import List, Optional, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType,
)
from app.core.config import settings
from app.services.chunking_service import ChunkData

logger = logging.getLogger(__name__)


class QdrantVectorStore:
    def __init__(self, url: Optional[str] = None):
        self.url = url or settings.QDRANT_URL
        self.client = QdrantClient(url=self.url)

    def ping(self) -> bool:
        """Checks connection health to Qdrant vector database."""
        try:
            self.client.get_collections()
            return True
        except Exception as exc:
            logger.error("Qdrant ping failed (%s).", type(exc).__name__)
            return False

    def ensure_collection(self, collection_name: Optional[str] = None, dimension: Optional[int] = None) -> str:
        """Ensures the Qdrant collection exists with appropriate vector parameters and metadata payload indexes."""
        target_name = collection_name or settings.QDRANT_COLLECTION_PREFIX
        target_dim = dimension or settings.EMBEDDING_DIMENSION

        collections = [c.name for c in self.client.get_collections().collections]
        if target_name not in collections:
            logger.info(f"Creating Qdrant collection '{target_name}' with vector dimension {target_dim} (Cosine)...")
            self.client.create_collection(
                collection_name=target_name,
                vectors_config=VectorParams(size=target_dim, distance=Distance.COSINE),
            )
            # Create payload field indexes for project_id and document_id metadata filtering
            self.client.create_payload_index(
                collection_name=target_name,
                field_name="project_id",
                field_schema=PayloadSchemaType.KEYWORD,
            )
            self.client.create_payload_index(
                collection_name=target_name,
                field_name="document_id",
                field_schema=PayloadSchemaType.KEYWORD,
            )

        return target_name

    def _generate_point_id(self, chunk_id: str) -> str:
        """Generates a deterministic UUID v5 from a chunk string ID for Qdrant point identity."""
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk_id))

    def upsert_chunks(
        self,
        chunks: List[ChunkData],
        vectors: List[List[float]],
        collection_name: Optional[str] = None
    ) -> int:
        """Upserts a batch of document chunk vectors and metadata payload into Qdrant."""
        if not chunks or not vectors or len(chunks) != len(vectors):
            return 0

        target_collection = self.ensure_collection(collection_name)
        points = []

        for chunk, vector in zip(chunks, vectors):
            point_id = self._generate_point_id(chunk.chunk_id)
            payload = {
                "project_id": chunk.project_id,
                "document_id": chunk.document_id,
                "chunk_id": chunk.chunk_id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "page_number": chunk.page_number,
                "section": chunk.section,
                "character_start": chunk.character_start,
                "character_end": chunk.character_end,
                "embedding_model": chunk.embedding_model or settings.EMBEDDING_MODEL,
            }
            points.append(PointStruct(id=point_id, vector=vector, payload=payload))

        self.client.upsert(collection_name=target_collection, points=points)
        logger.info(f"Upserted {len(points)} vector points into Qdrant collection '{target_collection}'.")
        return len(points)

    def delete_document_points(self, project_id: str, document_id: str, collection_name: Optional[str] = None) -> bool:
        """Deletes all vector points associated with a specific document from Qdrant."""
        target_collection = collection_name or settings.QDRANT_COLLECTION_PREFIX
        try:
            collections = [c.name for c in self.client.get_collections().collections]
            if target_collection not in collections:
                return True

            filter_condition = Filter(
                must=[
                    FieldCondition(key="project_id", match=MatchValue(value=project_id)),
                    FieldCondition(key="document_id", match=MatchValue(value=document_id)),
                ]
            )
            self.client.delete(collection_name=target_collection, points_selector=filter_condition)
            logger.info(f"Deleted vector points for document '{document_id}' in project '{project_id}'.")
            return True
        except Exception as exc:
            logger.error("Failed to delete Qdrant points for document %s (%s).", document_id, type(exc).__name__)
            return False

    def count_document_chunks(self, project_id: str, document_id: str, collection_name: Optional[str] = None) -> int:
        """Counts stored Qdrant vector points for a given document."""
        target_collection = collection_name or settings.QDRANT_COLLECTION_PREFIX
        try:
            filter_condition = Filter(
                must=[
                    FieldCondition(key="project_id", match=MatchValue(value=project_id)),
                    FieldCondition(key="document_id", match=MatchValue(value=document_id)),
                ]
            )
            result = self.client.count(collection_name=target_collection, count_filter=filter_condition)
            return result.count
        except Exception:
            return 0

    def search_dense(
        self,
        query_vector: List[float],
        project_id: str,
        document_ids: Optional[List[str]] = None,
        top_k: Optional[int] = None,
        min_score: Optional[float] = None,
        collection_name: Optional[str] = None,
    ) -> List[Any]:
        """Executes semantic dense vector similarity search with strict project isolation."""
        from app.schemas.rag import RetrievedChunk
        from qdrant_client.models import MatchAny

        target_collection = collection_name or settings.QDRANT_COLLECTION_PREFIX
        limit = top_k or settings.RAG_TOP_K_DENSE
        threshold = min_score if min_score is not None else settings.RAG_MIN_RELEVANCE_SCORE

        try:
            collections = [c.name for c in self.client.get_collections().collections]
            if target_collection not in collections:
                return []

            # Enforce strict project_id payload filter
            must_conditions = [
                FieldCondition(key="project_id", match=MatchValue(value=project_id))
            ]
            if document_ids:
                must_conditions.append(
                    FieldCondition(key="document_id", match=MatchAny(any=document_ids))
                )

            filter_condition = Filter(must=must_conditions)

            # Query Qdrant vector store
            query_res = self.client.query_points(
                collection_name=target_collection,
                query=query_vector,
                query_filter=filter_condition,
                limit=limit,
                score_threshold=threshold if threshold > 0.0 else None,
            )
            search_results = query_res.points


            retrieved_chunks: List[RetrievedChunk] = []
            for hit in search_results:
                payload = hit.payload or {}
                # Security sanity check: Ensure payload project_id matches requested project_id
                if str(payload.get("project_id")) != str(project_id):
                    continue

                retrieved_chunks.append(
                    RetrievedChunk(
                        chunk_id=payload.get("chunk_id", str(hit.id)),
                        document_id=str(payload.get("document_id")),
                        document_name=payload.get("document_name", "Document"),
                        project_id=str(payload.get("project_id")),
                        chunk_index=payload.get("chunk_index", 0),
                        text=payload.get("text", ""),
                        score=round(float(hit.score), 4),
                        retrieval_method="dense",
                        page_number=payload.get("page_number"),
                        section=payload.get("section"),
                        character_start=payload.get("character_start", 0),
                        character_end=payload.get("character_end", 0),
                        embedding_model=payload.get("embedding_model"),
                    )
                )

            # Deterministic sorting: score descending, then chunk_id ascending
            retrieved_chunks.sort(key=lambda x: (-x.score, x.chunk_id))
            return retrieved_chunks
        except Exception as exc:
            logger.error("Qdrant search failed for project %s (%s).", project_id, type(exc).__name__)
            return []

