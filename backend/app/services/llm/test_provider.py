import re
from app.services.llm.base import LLMProvider


class TestLLMProvider(LLMProvider):
    """Deterministic LLM Provider used ONLY inside automated pytest test suites."""

    async def generate(self, prompt: str, system_prompt: str) -> str:
        if not prompt or "No relevant document sources available" in prompt or "[SOURCE 1]" not in prompt:
            return "Based on the provided documents, there is insufficient context available to answer the question."

        # Parse source references from context
        sources = re.findall(r"\[SOURCE (\d+)\]", prompt)
        if not sources:
            return "Based on the provided documents, there is insufficient context available to answer the question."

        citation_tags = " ".join(f"[{s}]" for s in sources)
        return (
            f"Based on the provided document context, the requested information is verified. "
            f"Grounding reference: {citation_tags}."
        )
