import re
import math
from typing import List, Optional, Dict, Set
from app.core.config import settings
from app.schemas.rag import RetrievedChunk


class BM25Retriever:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Deterministic lowercase regex tokenization."""
        if not text:
            return []
        return re.findall(r"\w+", text.lower())

    def search(
        self,
        query: str,
        chunks: List[Dict],
        top_k: Optional[int] = None,
        document_ids: Optional[List[str]] = None,
    ) -> List[RetrievedChunk]:
        """Executes Okapi BM25 keyword scoring over a list of document chunk dicts."""
        k = top_k or settings.RAG_TOP_K_BM25
        query_tokens = self.tokenize(query)

        if not query_tokens or not chunks:
            return []

        # Filter chunks by document_ids if specified
        filtered_chunks = chunks
        if document_ids:
            doc_set = set(document_ids)
            filtered_chunks = [c for c in chunks if c.get("document_id") in doc_set]

        if not filtered_chunks:
            return []

        # Tokenize corpus chunks
        corpus_tokens = [self.tokenize(c.get("text", "")) for c in filtered_chunks]
        num_docs = len(filtered_chunks)
        doc_lengths = [len(tokens) for tokens in corpus_tokens]
        avg_doc_len = sum(doc_lengths) / num_docs if num_docs > 0 else 1.0

        # Calculate document frequencies
        doc_freqs: Dict[str, int] = {}
        for tokens in corpus_tokens:
            unique_terms = set(tokens)
            for term in unique_terms:
                doc_freqs[term] = doc_freqs.get(term, 0) + 1

        # Calculate BM25 score for each document
        scored_chunks: List[RetrievedChunk] = []

        for idx, (chunk_data, tokens) in enumerate(zip(filtered_chunks, corpus_tokens)):
            doc_len = doc_lengths[idx]
            term_counts: Dict[str, int] = {}
            for t in tokens:
                term_counts[t] = term_counts.get(t, 0) + 1

            score = 0.0
            for term in query_tokens:
                if term not in term_counts:
                    continue

                df = doc_freqs.get(term, 0)
                # BM25 IDF
                idf = math.log((num_docs - df + 0.5) / (df + 0.5) + 1.0)

                tf = term_counts[term]
                numerator = tf * (self.k1 + 1.0)
                denominator = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / avg_doc_len))
                score += idf * (numerator / denominator)

            if score > 0.0:
                scored_chunks.append(
                    RetrievedChunk(
                        chunk_id=chunk_data.get("chunk_id", f"{chunk_data.get('document_id')}_chunk_{chunk_data.get('chunk_index', idx)}"),
                        document_id=str(chunk_data.get("document_id")),
                        document_name=chunk_data.get("document_name", "Document"),
                        project_id=str(chunk_data.get("project_id")),
                        chunk_index=chunk_data.get("chunk_index", idx),
                        text=chunk_data.get("text", ""),
                        score=round(score, 4),
                        retrieval_method="sparse",
                        page_number=chunk_data.get("page_number"),
                        section=chunk_data.get("section"),
                        character_start=chunk_data.get("character_start", 0),
                        character_end=chunk_data.get("character_end", 0),
                        embedding_model=chunk_data.get("embedding_model"),
                    )
                )

        # Deterministic sorting: score descending, then chunk_id ascending
        scored_chunks.sort(key=lambda x: (-x.score, x.chunk_id))
        return scored_chunks[:k]
