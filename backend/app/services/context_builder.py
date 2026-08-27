from typing import List, Tuple
from app.core.config import settings
from app.schemas.rag import RetrievedChunk


class ContextBuilder:
    def __init__(self, max_context_chars: Optional[int] = None, top_k_context: Optional[int] = None):
        self.max_context_chars = max_context_chars or settings.RAG_MAX_CONTEXT_CHARS
        self.top_k_context = top_k_context or settings.RAG_TOP_K_CONTEXT

    def build_context(self, chunks: List[RetrievedChunk]) -> Tuple[str, List[RetrievedChunk]]:
        """Builds structured, bounded context string and returns selected chunks."""
        if not chunks:
            return "", []

        selected_chunks: List[RetrievedChunk] = []
        context_blocks: List[str] = []
        current_chars = 0

        # Limit to top_k_context candidates
        candidates = chunks[: self.top_k_context]
        seen_chunk_ids = set()

        for idx, chunk in enumerate(candidates, start=1):
            if chunk.chunk_id in seen_chunk_ids:
                continue

            seen_chunk_ids.add(chunk.chunk_id)

            # Metadata header
            page_str = f"Page: {chunk.page_number}" if chunk.page_number else "Page: N/A"
            section_str = f" | Section: {chunk.section}" if chunk.section else ""
            header = f"[SOURCE {idx}]\nDocument: {chunk.document_name}\n{page_str}{section_str}\nChunk ID: {chunk.chunk_id}\nContent:\n"
            
            block_text = f"{header}{chunk.text.strip()}\n"
            block_len = len(block_text)

            # Enforce max_context_chars budget
            if current_chars + block_len > self.max_context_chars:
                if not context_blocks:
                    # Truncate single oversized chunk safely
                    budget = self.max_context_chars - len(header) - 10
                    if budget > 50:
                        truncated_text = chunk.text[:budget].strip() + "..."
                        truncated_block = f"{header}{truncated_text}\n"
                        context_blocks.append(truncated_block)
                        selected_chunks.append(chunk)
                break

            context_blocks.append(block_text)
            selected_chunks.append(chunk)
            current_chars += block_len

        formatted_context = "\n---\n".join(context_blocks)
        return formatted_context, selected_chunks
