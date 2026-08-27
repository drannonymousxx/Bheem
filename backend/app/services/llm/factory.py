from typing import Optional
from app.core.config import settings
from app.services.llm.base import LLMProvider
from app.services.llm.ollama import OllamaProvider
from app.services.llm.openai import OpenAIProvider
from app.services.llm.test_provider import TestLLMProvider


class LLMFactory:
    @staticmethod
    def get_provider(provider_name: Optional[str] = None) -> LLMProvider:
        p_name = (provider_name or settings.LLM_PROVIDER).lower().strip()

        if p_name == "ollama":
            return OllamaProvider()
        elif p_name in ["openai", "vllm", "lmstudio"]:
            return OpenAIProvider()
        elif p_name in ["test", "mock", "pytest"]:
            return TestLLMProvider()
        elif p_name in ["none", "disabled", ""]:
            raise ValueError("LLM provider is currently set to 'none' or disabled.")
        else:
            raise ValueError(f"Unsupported LLM provider: '{p_name}'. Supported: 'ollama', 'openai', 'test'.")
