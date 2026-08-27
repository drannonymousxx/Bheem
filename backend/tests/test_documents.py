import io
import pytest
import pypdf
import docx
from bson import ObjectId

from app.core.config import settings
from app.services.document_extractors.factory import ExtractorFactory
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import QdrantVectorStore


def generate_synthetic_pdf() -> bytes:
    writer = pypdf.PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    # Write synthetic PDF structure
    stream = io.BytesIO()
    writer.write(stream)
    return stream.getvalue()


def generate_synthetic_docx() -> bytes:
    doc = docx.Document()
    doc.add_heading("Synthetic Title", level=1)
    doc.add_paragraph("Synthetic paragraph text for docx testing.")
    stream = io.BytesIO()
    doc.save(stream)
    return stream.getvalue()


@pytest.mark.asyncio
async def test_extractors_deterministic():
    txt_bytes = b"Hello world!\n\nThis is paragraph two."
    extractor = ExtractorFactory.get_extractor("sample.txt", txt_bytes)
    extracted = extractor.extract(txt_bytes)
    assert extracted.page_count == 1
    assert extracted.word_count == 6
    assert len(extracted.blocks) == 2


@pytest.mark.asyncio
async def test_markdown_extractor():
    md_bytes = b"# Header One\n\nParagraph text under header one.\n\n## Header Two\n\nMore paragraph text."
    extractor = ExtractorFactory.get_extractor("sample.md", md_bytes)
    extracted = extractor.extract(md_bytes)
    assert len(extracted.blocks) >= 2
    assert extracted.blocks[0].section_header == "Header One"


@pytest.mark.asyncio
async def test_chunking_deterministic_bounds():
    service = ChunkingService(chunk_size=100, chunk_overlap=20)
    txt_bytes = b"Paragraph line one.\n\n" + b"Word " * 100
    extractor = ExtractorFactory.get_extractor("sample.txt", txt_bytes)
    extracted = extractor.extract(txt_bytes)

    chunks_1 = service.chunk_document(extracted, "doc1", "proj1")
    chunks_2 = service.chunk_document(extracted, "doc1", "proj1")

    assert len(chunks_1) > 0
    assert len(chunks_1) == len(chunks_2)
    for c1, c2 in zip(chunks_1, chunks_2):
        assert c1.chunk_id == c2.chunk_id
        assert c1.text == c2.text
        assert c1.character_start == c2.character_start


@pytest.mark.asyncio
async def test_chunking_validation():
    with pytest.raises(ValueError):
        ChunkingService(chunk_size=0, chunk_overlap=10)
    with pytest.raises(ValueError):
        ChunkingService(chunk_size=100, chunk_overlap=100)


@pytest.mark.asyncio
async def test_real_embedding_service():
    embed_svc = EmbeddingService.get_instance()
    assert embed_svc.dimension == settings.EMBEDDING_DIMENSION
    vectors = embed_svc.embed_texts(["Test sentence for vector embedding."])
    assert len(vectors) == 1
    assert len(vectors[0]) == 384


@pytest.mark.asyncio
async def test_qdrant_vector_store_real_integration():
    vstore = QdrantVectorStore()
    if not vstore.ping():
        pytest.skip("Qdrant container is not reachable on http://localhost:6333")

    collection_name = settings.QDRANT_COLLECTION_PREFIX
    vstore.ensure_collection(collection_name, 384)

    embed_svc = EmbeddingService.get_instance()
    vectors = embed_svc.embed_texts(["Chunk text sample."])

    chunk_svc = ChunkingService(chunk_size=100, chunk_overlap=10)
    txt_bytes = b"Chunk text sample."
    extractor = ExtractorFactory.get_extractor("t.txt", txt_bytes)
    extracted = extractor.extract(txt_bytes)
    chunks = chunk_svc.chunk_document(extracted, "doc_test_1", "proj_test_1")

    upserted = vstore.upsert_chunks(chunks, vectors, collection_name)
    assert upserted == 1

    count = vstore.count_document_chunks("proj_test_1", "doc_test_1", collection_name)
    assert count == 1

    # Cleanup points
    deleted = vstore.delete_document_points("proj_test_1", "doc_test_1", collection_name)
    assert deleted is True


@pytest.mark.asyncio
async def test_api_document_lifecycle(async_client, cleanup_test_collections):
    # 1. Create a project
    proj_resp = await async_client.post("/api/v1/projects", json={"name": "Knowledge Base Test Project"})
    assert proj_resp.status_code == 201
    project_id = proj_resp.json()["data"]["id"]

    # 2. Upload valid TXT document
    txt_content = b"Knowledge Base Ingestion Document. Testing text extraction, chunking, and embedding."
    files = {"file": ("test_doc.txt", txt_content, "text/plain")}
    data = {"name": "Test Document", "description": "Phase 5 verification"}

    upload_resp = await async_client.post(f"/api/v1/projects/{project_id}/documents", files=files, data=data)
    assert upload_resp.status_code == 201
    doc = upload_resp.json()["data"]
    doc_id = doc["id"]
    assert doc["status"] == "ready"
    assert doc["chunk_count"] > 0

    # 3. Get document details
    get_resp = await async_client.get(f"/api/v1/documents/{doc_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["data"]["name"] == "Test Document"

    # 4. Inspect document chunks
    chunks_resp = await async_client.get(f"/api/v1/documents/{doc_id}/chunks")
    assert chunks_resp.status_code == 200
    chunks = chunks_resp.json()["data"]
    assert len(chunks) == doc["chunk_count"]

    # 5. Delete document
    del_resp = await async_client.delete(f"/api/v1/documents/{doc_id}")
    assert del_resp.status_code == 200

    # Confirm deletion
    get_del = await async_client.get(f"/api/v1/documents/{doc_id}")
    assert get_del.status_code == 404


@pytest.mark.asyncio
async def test_api_unsupported_file_rejection(async_client, cleanup_test_collections):
    proj_resp = await async_client.post("/api/v1/projects", json={"name": "Invalid File Test Project"})
    project_id = proj_resp.json()["data"]["id"]

    exe_bytes = b"MZ\x90\x00\x03\x00\x00\x00"
    files = {"file": ("malicious.exe", exe_bytes, "application/x-msdownload")}
    resp = await async_client.post(f"/api/v1/projects/{project_id}/documents", files=files)
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_api_invalid_project(async_client):
    invalid_proj_id = str(ObjectId())
    txt_content = b"Sample text content."
    files = {"file": ("sample.txt", txt_content, "text/plain")}
    resp = await async_client.post(f"/api/v1/projects/{invalid_proj_id}/documents", files=files)
    assert resp.status_code == 404
