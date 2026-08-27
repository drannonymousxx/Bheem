import pytest
from app.services.evaluation_service import EvaluationService


@pytest.mark.asyncio
async def test_deterministic_evaluation_math():
    # 1. Faithfulness test
    answer = "The system uses Okapi BM25 sparse search and Qdrant dense vectors."
    contexts = ["Okapi BM25 sparse search and Qdrant dense vectors are combined."]
    faithfulness = EvaluationService.compute_faithfulness(answer, contexts)
    assert faithfulness == 1.0

    # 2. Answer relevance test
    query = "What vector database is used?"
    answer = "The system uses Qdrant for vector database storage."
    relevance = EvaluationService.compute_answer_relevance(query, answer)
    assert relevance > 0.0

    # 3. Context precision test
    contexts = [
        "Qdrant vector database is high performance.",
        "Unrelated document content about pets."
    ]
    precision = EvaluationService.compute_context_precision(query, None, contexts)
    assert precision == 1.0

    # 4. Context recall test
    gt = "Qdrant vector database"
    recall = EvaluationService.compute_context_recall(gt, query, contexts)
    assert recall == 1.0


@pytest.mark.asyncio
async def test_evaluation_api_lifecycle(async_client):
    # 1. Create Project
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Eval Test Project"})
    assert proj_res.status_code == 201
    project_id = proj_res.json()["data"]["id"]

    # 2. Run Benchmark Evaluation
    eval_payload = {
        "name": "RAG Quality Benchmark v1",
        "description": "Initial test suite for project retrieval quality",
        "test_cases": [
            {
                "query": "What is Bheem?",
                "ground_truth": "Bheem is an AI & Data Science workspace.",
                "generated_answer": "Bheem is a workspace for AI and Data Science.",
                "retrieved_contexts": ["Bheem is a unified Desktop and Web AI workspace."]
            }
        ]
    }
    run_res = await async_client.post(
        f"/api/v1/projects/{project_id}/evaluations/run",
        json=eval_payload
    )
    assert run_res.status_code == 201
    eval_data = run_res.json()["data"]
    assert eval_data["id"] is not None
    assert eval_data["metrics"]["faithfulness"] >= 0.0
    assert eval_data["metrics"]["overall_score"] > 0.0

    # 3. List Evaluations for Project
    list_res = await async_client.get(f"/api/v1/projects/{project_id}/evaluations")
    assert list_res.status_code == 200
    assert len(list_res.json()["data"]) == 1

    # 4. Get Evaluation Detail
    eval_id = eval_data["id"]
    get_res = await async_client.get(f"/api/v1/evaluations/{eval_id}")
    assert get_res.status_code == 200
    assert get_res.json()["data"]["name"] == "RAG Quality Benchmark v1"


@pytest.mark.asyncio
async def test_evaluation_cross_project_isolation(async_client):
    proj_a = await async_client.post("/api/v1/projects", json={"name": "Eval Proj A"})
    pid_a = proj_a.json()["data"]["id"]

    proj_b = await async_client.post("/api/v1/projects", json={"name": "Eval Proj B"})
    pid_b = proj_b.json()["data"]["id"]

    # Run eval in Project A
    await async_client.post(
        f"/api/v1/projects/{pid_a}/evaluations/run",
        json={
            "name": "Proj A Eval",
            "test_cases": [{"query": "q", "generated_answer": "a"}]
        }
    )

    # List Project B evaluations
    list_b = await async_client.get(f"/api/v1/projects/{pid_b}/evaluations")
    assert list_b.status_code == 200
    assert len(list_b.json()["data"]) == 0
