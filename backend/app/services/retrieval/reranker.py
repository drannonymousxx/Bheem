from abc import ABC, abstractmethod
from typing import List, Optional
from app.schemas.rag import RetrievedChunk


class Reranker(ABC):
    @abstractmethod
    def rerank(self, query: str, chunks: List[RetrievedChunk], top_k: Optional[int] = None) -> List[RetrievedChunk]:
        """Reranks candidate retrieved chunks for a query."""
        pass


class IdentityReranker(Reranker):
    def rerank(self, query: str, chunks: List[RetrievedChunk], top_k: Optional[int] = None) -> List[RetrievedChunk]:
        """Pass-through reranker preserving deterministic RRF ordering."""
        if not chunks:
            return []
        if top_k is not None:
            return chunks[:top_k]
        return chunks
