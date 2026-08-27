from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class DocumentChunkResponse(BaseModel):
    chunk_id: str
    document_id: str
    project_id: str
    chunk_index: int
    text: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    character_start: int
    character_end: int
    embedding_model: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentResponse(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str] = None
    original_filename: str
    file_type: str
    mime_type: str
    file_size: int
    status: str  # uploaded, processing, indexing, ready, failed
    error_message: Optional[str] = None
    page_count: int = 0
    character_count: int = 0
    word_count: int = 0
    chunk_count: int = 0
    embedding_model: Optional[str] = None
    embedding_dimension: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
