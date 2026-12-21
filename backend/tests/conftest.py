import pytest
import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import settings
from app.core.database import get_db, db_manager
from app.main import app


TEST_DB_NAME = settings.MONGODB_DATABASE_TEST or "bheem_test"


@pytest_asyncio.fixture
async def test_db_client() -> AsyncGenerator[AsyncMongoClient, None]:
    """Session fixture establishing connection to test MongoDB instance."""
    client = AsyncMongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=2000)
    try:
        # Ping MongoDB database to confirm connectivity
        await client.admin.command("ping")
    except Exception:
        await client.close()
        pytest.skip(
            "MongoDB connection unavailable. Skipping database integration tests."
        )

    if not TEST_DB_NAME.endswith("_test") or TEST_DB_NAME == settings.MONGODB_DATABASE:
        await client.close()
        pytest.fail("Use a separate database ending in _test for destructive integration fixtures.")

    # Store test client and db in db_manager so dependencies resolve cleanly
    db_manager.client = client
    db_manager.db = client[TEST_DB_NAME]

    # Always start each test with a pristine clean database
    try:
        await client.drop_database(TEST_DB_NAME)
    except Exception:
        pass

    yield client

    # Cleanup: Drop test database after test completes
    try:
        await client.drop_database(TEST_DB_NAME)
        await client.close()
    except Exception:
        pass
    db_manager.client = None
    db_manager.db = None



@pytest_asyncio.fixture
async def cleanup_test_collections(test_db_client: AsyncMongoClient):
    """Function fixture dropping test collections before each test run."""
    test_db = test_db_client[TEST_DB_NAME]
    try:
        collections = await test_db.list_collection_names()
        for col in collections:
            await test_db[col].delete_many({})
    except Exception:
        pass
    yield




@pytest_asyncio.fixture
async def async_client(test_db_client: AsyncMongoClient) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client fixture configured to query the FastAPI app connected to test DB."""
    test_db = test_db_client[TEST_DB_NAME]
    original_llm_provider = settings.LLM_PROVIDER
    settings.LLM_PROVIDER = "test"

    async def override_get_db() -> AsyncDatabase:
        return test_db

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://localhost:8000") as client:
        yield client

    app.dependency_overrides.clear()
    settings.LLM_PROVIDER = original_llm_provider

