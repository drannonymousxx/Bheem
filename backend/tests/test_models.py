import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_model_registry_registration_and_prediction_flow(async_client: AsyncClient):
    # 1. Create Project
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Model Registry Proj"})
    assert proj_res.status_code == 201
    project_id = proj_res.json()["data"]["id"]

    # 2. Upload Dataset
    synthetic_csv = b"monthly_charges,tenure,contract,churn\n25.0,1,month-to-month,0\n65.0,12,one-year,1\n80.0,24,two-year,0\n30.0,18,month-to-month,0\n110.0,48,one-year,1\n45.0,6,two-year,0\n70.0,15,month-to-month,0\n85.0,30,two-year,1\n"
    files = {"file": ("churn.csv", synthetic_csv, "text/csv")}
    ds_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)

    assert ds_res.status_code == 201
    dataset_id = ds_res.json()["data"]["id"]

    # 3. Create & Run Experiment
    exp_payload = {
        "dataset_id": dataset_id,
        "name": "RF Model Registry Candidate",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges", "tenure", "contract"],
        "model_type": "random_forest_classifier",
        "model_parameters": {"n_estimators": 10, "random_state": 42},
        "preprocessing_config": {"test_size": 0.20, "random_state": 42}
    }
    exp_res = await async_client.post(f"/api/v1/projects/{project_id}/experiments", json=exp_payload)
    assert exp_res.status_code == 201
    exp_id = exp_res.json()["data"]["id"]

    run_res = await async_client.post(f"/api/v1/experiments/{exp_id}/run")
    assert run_res.status_code == 200
    assert run_res.json()["data"]["status"] == "completed"

    # 4. Register Model in Registry
    reg_payload = {
        "experiment_id": exp_id,
        "name": "Customer Churn RF Classifier",
        "description": "Production candidate Random Forest model for churn prediction"
    }
    reg_res = await async_client.post(f"/api/v1/projects/{project_id}/models/register", json=reg_payload)
    assert reg_res.status_code == 201
    model_data = reg_res.json()["data"]
    assert model_data["version"] == "v1.0"
    model_id = model_data["id"]

    # Register second model with same name -> version v1.1
    reg_res_2 = await async_client.post(f"/api/v1/projects/{project_id}/models/register", json=reg_payload)
    assert reg_res_2.status_code == 201
    assert reg_res_2.json()["data"]["version"] == "v1.1"

    # 5. List Registered Models
    list_res = await async_client.get(f"/api/v1/projects/{project_id}/models")
    assert list_res.status_code == 200
    assert len(list_res.json()["data"]) == 2

    # 6. Download Model Artifact (.joblib)
    dl_res = await async_client.get(f"/api/v1/models/{model_id}/download")
    assert dl_res.status_code == 200
    assert len(dl_res.content) > 0

    # 7. Execute Real-Time Inference Prediction
    pred_payload = {
        "inputs": [
            {"monthly_charges": 25.0, "tenure": 1, "contract": "month-to-month"},
            {"monthly_charges": 110.0, "tenure": 48, "contract": "one-year"}
        ]
    }
    pred_res = await async_client.post(f"/api/v1/models/{model_id}/predict", json=pred_payload)
    assert pred_res.status_code == 200
    pred_data = pred_res.json()["data"]
    assert len(pred_data["predictions"]) == 2
    assert pred_data["probabilities"] is not None


@pytest.mark.asyncio
async def test_model_registry_validation_and_security(async_client):
    proj_a = await async_client.post("/api/v1/projects", json={"name": "Validation Proj A"})
    pid_a = proj_a.json()["data"]["id"]

    proj_b = await async_client.post("/api/v1/projects", json={"name": "Validation Proj B"})
    pid_b = proj_b.json()["data"]["id"]

    # Register with invalid experiment ID
    reg_bad_exp = await async_client.post(
        f"/api/v1/projects/{pid_a}/models/register",
        json={"experiment_id": "60d5ecf8f1b2c51234567890", "name": "Invalid Exp Model"}
    )
    assert reg_bad_exp.status_code == 404

    # Register in wrong project
    # Non-existent model ID prediction
    pred_bad_id = await async_client.post(
        "/api/v1/models/60d5ecf8f1b2c51234567890/predict",
        json={"inputs": [{"a": 1}]}
    )
    assert pred_bad_id.status_code == 404
