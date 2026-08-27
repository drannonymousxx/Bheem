from dataclasses import dataclass
from typing import List, Optional
from app.core.config import settings
from app.services.document_extractors.base import ExtractedDocument, TextBlock


@dataclass
class ChunkData:
    chunk_id: str
    document_id: str
    project_id: str
    chunk_index: int
    text: str
    page_number: Optional[int]
    section: Optional[str]
    character_start: int
    character_end: int
    embedding_model: Optional[str] = None


class ChunkingService:
    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):
        self.chunk_size = chunk_size if chunk_size is not None else settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap if chunk_overlap is not None else settings.CHUNK_OVERLAP

        self._validate_config()

    def _validate_config(self) -> None:
        if self.chunk_size <= 0:
            raise ValueError(f"CHUNK_SIZE must be > 0. Got: {self.chunk_size}")
        if self.chunk_overlap < 0:
            raise ValueError(f"CHUNK_OVERLAP must be >= 0. Got: {self.chunk_overlap}")
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                f"CHUNK_OVERLAP ({self.chunk_overlap}) must be strictly less than CHUNK_SIZE ({self.chunk_size})"
            )

    def chunk_document(
        self,
        extracted_doc: ExtractedDocument,
        document_id: str,
        project_id: str,
        embedding_model: Optional[str] = None
    ) -> List[ChunkData]:
        if not extracted_doc.blocks or not extracted_doc.full_text.strip():
            return []

        chunks: List[ChunkData] = []
        step = self.chunk_size - self.chunk_overlap

        # Build character-level mapping to blocks for page_number & section metadata
        char_map = []
        for block in extracted_doc.blocks:
            txt = block.text
            for _ in range(len(txt)):
                char_map.append((block.page_number, block.section_header))
            # Separator space/newline
            char_map.append((block.page_number, block.section_header))

        full_text = extracted_doc.full_text
        text_len = len(full_text)
        start = 0
        chunk_index = 0

        while start < text_len:
            end = min(start + self.chunk_size, text_len)
            chunk_text = full_text[start:end].strip()

            if chunk_text:
                # Metadata lookup for start position
                meta_idx = min(start, len(char_map) - 1)
                page_num, section = char_map[meta_idx] if char_map else (None, None)

                stable_chunk_id = f"{document_id}_chunk_{chunk_index}"

                chunks.append(
                    ChunkData(
                        chunk_id=stable_chunk_id,
                        document_id=document_id,
                        project_id=project_id,
                        chunk_index=chunk_index,
                        text=chunk_text,
                        page_number=page_num,
                        section=section,
                        character_start=start,
                        character_end=end,
                        embedding_model=embedding_model,
                    )
                )
                chunk_index += 1

            if end >= text_len:
                break
            start += step

        return chunks
