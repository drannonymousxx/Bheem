import logging
from typing import List, Optional
from sentence_transformers import SentenceTransformer
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    _instance: Optional["EmbeddingService"] = None

    def __init__(self, model_name: Optional[str] = None, device: str = "cpu"):
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.device = device
        
        logger.info(f"Initializing EmbeddingService with model '{self.model_name}' on device '{self.device}'...")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        
        # Detect actual embedding dimension
        dummy_vector = self.model.encode("test", normalize_embeddings=True)
        self.dimension = len(dummy_vector)

        # Validate against configured dimension
        if self.dimension != settings.EMBEDDING_DIMENSION:
            logger.warning(
                f"Detected embedding dimension {self.dimension} differs from configured "
                f"settings.EMBEDDING_DIMENSION {settings.EMBEDDING_DIMENSION}. Updating active dimension."
            )

    @classmethod
    def get_instance(cls) -> "EmbeddingService":
        """Singleton accessor ensuring SentenceTransformer is instantiated once per process."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generates normalized vector embeddings for a batch of text chunks."""
        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        """Generates a single normalized vector embedding for search queries."""
        embedding = self.model.encode(
            query,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embedding.tolist()
