from typing import List, Dict, Optional
from app.core.config import settings
from app.schemas.rag import RetrievedChunk


class HybridRetriever:
    def __init__(self, rrf_k: Optional[int] = None):
        self.rrf_k = rrf_k if rrf_k is not None else settings.RAG_RRF_K

    def fuse(
        self,
        dense_chunks: List[RetrievedChunk],
        sparse_chunks: List[RetrievedChunk],
        top_k: Optional[int] = None,
    ) -> List[RetrievedChunk]:
        """Combines dense and sparse search results using Reciprocal Rank Fusion (RRF)."""
        limit = top_k or settings.RAG_TOP_K_FUSION

        # Map chunk_id to Chunk object and track RRF scores & origin sources
        chunks_map: Dict[str, RetrievedChunk] = {}
        rrf_scores: Dict[str, float] = {}
        found_in_dense: Dict[str, bool] = {}
        found_in_sparse: Dict[str, bool] = {}

        # 1. Process Dense Ranks (1-based rank)
        for rank_idx, chunk in enumerate(dense_chunks, start=1):
            cid = chunk.chunk_id
            chunks_map[cid] = chunk
            found_in_dense[cid] = True
            rrf_contrib = 1.0 / (self.rrf_k + rank_idx)
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + rrf_contrib

        # 2. Process Sparse Ranks (1-based rank)
        for rank_idx, chunk in enumerate(sparse_chunks, start=1):
            cid = chunk.chunk_id
            if cid not in chunks_map:
                chunks_map[cid] = chunk
            found_in_sparse[cid] = True
            rrf_contrib = 1.0 / (self.rrf_k + rank_idx)
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + rrf_contrib

        # 3. Build fused results list
        fused: List[RetrievedChunk] = []
        for cid, base_chunk in chunks_map.items():
            in_d = found_in_dense.get(cid, False)
            in_s = found_in_sparse.get(cid, False)
            method = "hybrid" if (in_d and in_s) else ("dense" if in_d else "sparse")

            fused.append(
                RetrievedChunk(
                    chunk_id=base_chunk.chunk_id,
                    document_id=base_chunk.document_id,
                    document_name=base_chunk.document_name,
                    project_id=base_chunk.project_id,
                    chunk_index=base_chunk.chunk_index,
                    text=base_chunk.text,
                    score=round(rrf_scores[cid], 6),
                    retrieval_method=method,
                    page_number=base_chunk.page_number,
                    section=base_chunk.section,
                    character_start=base_chunk.character_start,
                    character_end=base_chunk.character_end,
                    embedding_model=base_chunk.embedding_model,
                )
            )

        # 4. Deterministic tie-breaking: RRF score descending, then chunk_id ascending
        fused.sort(key=lambda x: (-x.score, x.chunk_id))
        return fused[:limit]
