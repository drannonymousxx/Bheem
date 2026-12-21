import logging
import httpx
from typing import Optional
from urllib.parse import urlsplit
from app.core.config import settings
from app.services.llm.base import LLMProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        raw_url = base_url or settings.LLM_BASE_URL or "https://api.openai.com/v1"
        self.base_url = raw_url.rstrip("/")
        if not self.base_url.endswith("/v1"):
            self.base_url = f"{self.base_url}/v1"

        self.model = model or settings.LLM_MODEL or "gpt-4o-mini"
        self.api_key = api_key or settings.LLM_API_KEY

    async def generate(self, prompt: str, system_prompt: str) -> str:
        if not self.api_key and "openai.com" in self.base_url:
            raise RuntimeError("LLM_API_KEY is not configured for OpenAI provider.")

        endpoint = urlsplit(self.base_url)
        if self.api_key and endpoint.scheme != "https" and endpoint.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise RuntimeError("Remote LLM endpoints must use HTTPS when an API key is configured.")
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.0,
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                choices = data.get("choices", [])
                if not choices:
                    return ""
                return choices[0].get("message", {}).get("content", "").strip()
        except httpx.HTTPStatusError as http_err:
            raise RuntimeError(f"OpenAI API returned HTTP {http_err.response.status_code}.") from None
        except Exception as exc:
            logger.error("OpenAI generation failed (%s).", type(exc).__name__)
            raise RuntimeError("OpenAI generation failed.") from None
