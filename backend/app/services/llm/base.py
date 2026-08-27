from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str) -> str:
        """Asynchronously generates text from prompt and system instructions."""
        pass
