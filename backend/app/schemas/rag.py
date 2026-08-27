from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class SearchQuery(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000, description="Natural language search query")
    document_ids: Optional[List[str]] = Field(None, description="Optional document ID filters")
    top_k: Optional[int] = Field(None, ge=1, le=100, description="Number of top chunks to retrieve")
    min_score: Optional[float] = Field(None, ge=0.0, description="Minimum relevance score threshold")


class RetrievedChunk(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    project_id: str
    chunk_index: int
    text: str
    score: float
    retrieval_method: str  # "dense", "sparse", "hybrid"
    page_number: Optional[int] = None
    section: Optional[str] = None
    character_start: int
    character_end: int
    embedding_model: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class RetrievalResult(BaseModel):
    query: str
    project_id: str
    chunks: List[RetrievedChunk]
    dense_count: int
    sparse_count: int
    fused_count: int


class Citation(BaseModel):
    citation_index: int
    document_id: str
    document_name: str
    chunk_id: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    quoted_text: str

    model_config = ConfigDict(from_attributes=True)


class RAGAnswer(BaseModel):
    query: str
    answer: str
    citations: List[Citation]
    retrieval: RetrievalResult
    is_sufficient: bool = True


class ChatMessage(BaseModel):
    id: Optional[str] = None
    conversation_id: str
    project_id: str
    role: str  # "user" | "assistant"
    content: str
    citations: List[Citation] = Field(default_factory=list)
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="User question or prompt")
    conversation_id: Optional[str] = Field(None, description="Existing conversation thread ID")
    document_ids: Optional[List[str]] = Field(None, description="Optional document filters")


class ChatResponse(BaseModel):
    conversation_id: str
    user_message: ChatMessage
    assistant_message: ChatMessage
    retrieval_summary: Dict[str, Any]


class RAGHealthResponse(BaseModel):
    status: str
    mongodb: str
    qdrant: str
    embedding: str
    llm_provider: str
    llm_model: str
