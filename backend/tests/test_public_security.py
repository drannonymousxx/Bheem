import httpx
import pytest

from app.api.v1.datasets import get_dataset_service
from app.api.v1.documents import get_kb_service
from app.core.config import settings
from app.main import app
from app.services.llm.openai import OpenAIProvider


@pytest.mark.asyncio
async def test_local_hosts_and_origins():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://localhost:8000"
    ) as client:
        response = await client.get("/api/v1/health", headers={"Origin": "http://localhost:3000"})
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == "http://localhost:3000"

        response = await client.post("/api/v1/projects", headers={"Origin": "https://example.invalid"})
        assert response.status_code == 403

        response = await client.get("/api/v1/health", headers={"Host": "example.invalid"})
        assert response.status_code == 400


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "endpoint, service, setting, filename",
    [
        ("datasets", get_dataset_service, "MAX_DATASET_SIZE_MB", "example.csv"),
        ("documents", get_kb_service, "MAX_DOCUMENT_SIZE_MB", "example.txt"),
    ],
)
async def test_upload_rejects_over_limit(monkeypatch, endpoint, service, setting, filename):
    monkeypatch.setattr(settings, setting, 0)
    app.dependency_overrides[service] = lambda: object()
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost:8000"
        ) as client:
            response = await client.post(
                f"/api/v1/projects/0123456789abcdef01234567/{endpoint}",
                files={"file": (filename, b"data")},
            )
            assert response.status_code == 413
    finally:
        app.dependency_overrides.pop(service, None)


@pytest.mark.asyncio
async def test_provider_errors_do_not_disclose_response(monkeypatch):
    async_client = httpx.AsyncClient

    def respond(request):
        return httpx.Response(401, text="example confidential upstream response")

    monkeypatch.setattr(
        httpx, "AsyncClient",
        lambda **kwargs: async_client(transport=httpx.MockTransport(respond), **kwargs),
    )
    provider = OpenAIProvider(base_url="https://example.invalid", api_key="test-only")
    with pytest.raises(RuntimeError, match=r"^OpenAI API returned HTTP 401\.$"):
        await provider.generate("test", "test")


@pytest.mark.asyncio
async def test_provider_rejects_unencrypted_remote_credentials():
    provider = OpenAIProvider(base_url="http://example.invalid", api_key="test-only")
    with pytest.raises(RuntimeError, match="must use HTTPS"):
        await provider.generate("test", "test")
