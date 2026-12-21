from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "bheem"
    MONGODB_DATABASE_TEST: str = "bheem_test"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    STORAGE_DIR: str = "storage/uploads"
    MAX_DATASET_SIZE_MB: int = 100
    MAX_TRAINING_ROWS: int = 50000

    # Qdrant & Embedding Settings (Phase 5)
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION_PREFIX: str = "bheem_docs"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    MAX_DOCUMENT_SIZE_MB: int = 25
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    # Phase 6: Hybrid RAG & LLM Settings
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "llama3.2"
    LLM_BASE_URL: str = "http://localhost:11434"
    LLM_API_KEY: str = ""
    RAG_TOP_K_DENSE: int = 10
    RAG_TOP_K_BM25: int = 10
    RAG_TOP_K_FUSION: int = 10
    RAG_TOP_K_CONTEXT: int = 5
    RAG_RRF_K: int = 60
    RAG_MAX_CONTEXT_CHARS: int = 4000
    RAG_MIN_RELEVANCE_SCORE: float = 0.0


    @field_validator("CORS_ORIGINS", mode="before")
    def parse_cors_origins(cls, v: Union[List[str], str]) -> List[str]:
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                import json
                return json.loads(v)
            return [i.strip() for i in v.split(",")]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
