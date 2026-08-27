from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass, field


@dataclass
class TextBlock:
    text: str
    page_number: Optional[int] = None
    section_header: Optional[str] = None
    character_offset: int = 0


@dataclass
class ExtractedDocument:
    blocks: List[TextBlock] = field(default_factory=list)
    full_text: str = ""
    page_count: int = 0
    character_count: int = 0
    word_count: int = 0


class DocumentExtractor(ABC):
    @abstractmethod
    def extract(self, file_bytes: bytes) -> ExtractedDocument:
        """Extracts text blocks and document statistics from raw file bytes."""
        pass
