import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_project(async_client: AsyncClient):
    payload = {
        "name": "Telecom Churn Analysis",
        "description": "Classification model predicting customer churn",
        "tags": ["tabular", "classification"]
    }
    response = await async_client.post("/api/v1/projects", json=payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    assert res_data["data"]["name"] == "Telecom Churn Analysis"
    assert res_data["data"]["description"] == "Classification model predicting customer churn"
    assert res_data["data"]["tags"] == ["tabular", "classification"]
    assert "id" in res_data["data"]
    assert len(res_data["data"]["id"]) == 24


@pytest.mark.asyncio
async def test_list_projects(async_client: AsyncClient):
    # Create two test projects
    await async_client.post("/api/v1/projects", json={"name": "Project One"})
    await async_client.post("/api/v1/projects", json={"name": "Project Two"})

    response = await async_client.get("/api/v1/projects")
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["success"] is True
    assert len(res_data["data"]) == 2


@pytest.mark.asyncio
async def test_get_project_success(async_client: AsyncClient):
    create_res = await async_client.post("/api/v1/projects", json={"name": "Get Test Project"})
    project_id = create_res.json()["data"]["id"]

    response = await async_client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["data"]["id"] == project_id
    assert res_data["data"]["name"] == "Get Test Project"


@pytest.mark.asyncio
async def test_get_project_not_found(async_client: AsyncClient):
    non_existent_id = "507f1f77bcf86cd799439011"
    response = await async_client.get(f"/api/v1/projects/{non_existent_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_project_invalid_id(async_client: AsyncClient):
    invalid_id = "invalid-project-id"
    response = await async_client.get(f"/api/v1/projects/{invalid_id}")
    assert response.status_code == 400
    assert "invalid project id format" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_update_project_success(async_client: AsyncClient):
    create_res = await async_client.post(
        "/api/v1/projects",
        json={"name": "Original Name", "description": "Original Description"}
    )
    project_id = create_res.json()["data"]["id"]

    update_payload = {"name": "Updated Name", "tags": ["updated"]}
    response = await async_client.patch(f"/api/v1/projects/{project_id}", json=update_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["data"]["name"] == "Updated Name"
    assert res_data["data"]["description"] == "Original Description"
    assert res_data["data"]["tags"] == ["updated"]


@pytest.mark.asyncio
async def test_update_project_not_found(async_client: AsyncClient):
    non_existent_id = "507f1f77bcf86cd799439011"
    response = await async_client.patch(
        f"/api/v1/projects/{non_existent_id}",
        json={"name": "Updated Name"}
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_project_success(async_client: AsyncClient):
    create_res = await async_client.post("/api/v1/projects", json={"name": "Delete Me"})
    project_id = create_res.json()["data"]["id"]

    response = await async_client.delete(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200

    # Verify deletion
    get_res = await async_client.get(f"/api/v1/projects/{project_id}")
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_delete_project_not_found(async_client: AsyncClient):
    non_existent_id = "507f1f77bcf86cd799439011"
    response = await async_client.delete(f"/api/v1/projects/{non_existent_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_project_invalid_payload(async_client: AsyncClient):
    response = await async_client.post("/api/v1/projects", json={"name": ""})
    assert response.status_code == 422
