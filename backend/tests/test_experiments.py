import math
import io
import pytest
import pandas as pd
import numpy as np
from httpx import AsyncClient
import polars as pl

from app.core.config import settings
from app.services.ml.model_factory import ModelFactory
from app.services.ml.preprocessor import PreprocessingPipelineBuilder
from app.services.ml.evaluator import Evaluator
from app.services.ml_training_service import MLTrainingService


@pytest.fixture
def synthetic_classification_df() -> pd.DataFrame:
    return pd.DataFrame({
        "monthly_charges": [25.0, 65.0, 80.0, 30.0, 95.0, 55.0, 110.0, 45.0, 70.0, 85.0] * 5,
        "tenure": [1, 12, 24, 3, 36, 18, 48, 6, 15, 30] * 5,
        "contract": ["month-to-month", "one-year", "two-year", "month-to-month", "two-year"] * 10,
        "churn": [0, 1, 0, 0, 1, 0, 1, 0, 0, 1] * 5
    })


@pytest.fixture
def synthetic_regression_df() -> pd.DataFrame:
    return pd.DataFrame({
        "bedrooms": [2, 3, 4, 2, 3, 5, 4, 3, 2, 4] * 5,
        "sqft": [1200.0, 1800.0, 2400.0, 1100.0, 1950.0, 3200.0, 2500.0, 1750.0, 1300.0, 2600.0] * 5,
        "location": ["Suburbs", "City", "City", "Suburbs", "Rural"] * 10,
        "price": [250000.0, 380000.0, 520000.0, 230000.0, 390000.0, 750000.0, 540000.0, 370000.0, 260000.0, 560000.0] * 5
    })


@pytest.fixture
def synthetic_classification_csv_bytes(synthetic_classification_df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    synthetic_classification_df.to_csv(buffer, index=False)
    return buffer.getvalue()


@pytest.fixture
def synthetic_regression_csv_bytes(synthetic_regression_df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    synthetic_regression_df.to_csv(buffer, index=False)
    return buffer.getvalue()


# ============================================================
# STANDALONE UNIT TESTS (No DB required)
# ============================================================

def test_model_factory_allowlist_and_validation():
    # Valid Classification models
    lr = ModelFactory.validate_and_create("classification", "logistic_regression", {"C": 0.5, "max_iter": 200})
    assert lr.__class__.__name__ == "LogisticRegression"

    rf_c = ModelFactory.validate_and_create("classification", "random_forest_classifier", {"n_estimators": 50})
    assert rf_c.__class__.__name__ == "RandomForestClassifier"

    # Valid Regression models
    lin_reg = ModelFactory.validate_and_create("regression", "linear_regression", {})
    assert lin_reg.__class__.__name__ == "LinearRegression"

    rf_r = ModelFactory.validate_and_create("regression", "random_forest_regressor", {"n_estimators": 30})
    assert rf_r.__class__.__name__ == "RandomForestRegressor"

    # Rejection of invalid model type
    with pytest.raises(ValueError, match="Invalid model_type"):
        ModelFactory.validate_and_create("classification", "custom_unsupported_model", {})

    # Rejection of problem type mismatch
    with pytest.raises(ValueError, match="Invalid model_type"):
        ModelFactory.validate_and_create("regression", "logistic_regression", {})


def test_preprocessing_no_data_leakage(synthetic_classification_df: pd.DataFrame):
    X = synthetic_classification_df[["monthly_charges", "tenure", "contract"]]

    # Split manually
    X_train = X.iloc[:30]
    X_test = X.iloc[30:]

    X_train_proc, X_test_proc, preprocessor = PreprocessingPipelineBuilder.build_and_fit(X_train, X_test)

    # Verify fitted parameters are derived ONLY from X_train
    assert X_train_proc.shape[0] == 30
    assert X_test_proc.shape[0] == 20
    # Mean derived from training set numeric features
    mean_monthly = X_train["monthly_charges"].mean()
    scaler_mean = preprocessor.named_transformers_["num"].named_steps["scaler"].mean_[0]
    assert math.isclose(scaler_mean, mean_monthly, rel_tol=1e-5)


def test_evaluator_classification_and_confusion_matrix():
    y_test = np.array([0, 1, 0, 1, 0, 1, 0, 0])
    y_pred = np.array([0, 1, 0, 1, 0, 0, 0, 1])
    y_prob = np.array([
        [0.9, 0.1], [0.2, 0.8], [0.8, 0.2], [0.1, 0.9],
        [0.7, 0.3], [0.6, 0.4], [0.85, 0.15], [0.4, 0.6]
    ])

    metrics, cm = Evaluator.evaluate_classification(y_test, y_pred, y_prob)

    assert "accuracy" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "f1_score" in metrics
    assert "roc_auc" in metrics
    assert metrics["accuracy"] == 0.75
    assert cm["labels"] == ["0", "1"]
    assert cm["matrix"] == [[4, 1], [1, 2]]


def test_evaluator_regression():
    y_test = np.array([100.0, 200.0, 300.0, 400.0])
    y_pred = np.array([110.0, 190.0, 310.0, 390.0])

    metrics = Evaluator.evaluate_regression(y_test, y_pred)

    assert metrics["mae"] == 10.0
    assert metrics["mse"] == 100.0
    assert metrics["rmse"] == 10.0
    assert metrics["r2_score"] > 0.95


# ============================================================
# END-TO-END INTEGRATION TESTS (Uses Async Client / DB)
# ============================================================

@pytest.mark.asyncio
async def test_classification_experiment_logistic_regression(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Classif Proj"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("churn.csv", synthetic_classification_csv_bytes, "text/csv")}
    ds_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = ds_res.json()["data"]["id"]

    exp_payload = {
        "dataset_id": dataset_id,
        "name": "Logistic Regression Churn Baseline",
        "description": "Baseline classification model",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges", "tenure", "contract"],
        "model_type": "logistic_regression",
        "model_parameters": {"C": 1.0, "max_iter": 500},
        "preprocessing_config": {
            "test_size": 0.20,
            "random_state": 42,
            "averaging_strategy": "macro"
        }
    }

    create_res = await async_client.post(
        f"/api/v1/projects/{project_id}/experiments",
        json=exp_payload
    )
    assert create_res.status_code == 201
    exp_id = create_res.json()["data"]["id"]
    assert create_res.json()["data"]["status"] == "created"

    run_res = await async_client.post(f"/api/v1/experiments/{exp_id}/run")
    assert run_res.status_code == 200
    exp_data = run_res.json()["data"]
    assert exp_data["status"] == "completed"
    assert exp_data["metrics"] is not None
    assert "accuracy" in exp_data["metrics"]
    assert "f1_score" in exp_data["metrics"]
    assert exp_data["metrics"]["accuracy"] > 0.0
    assert exp_data["confusion_matrix"] is not None
    assert "labels" in exp_data["confusion_matrix"]
    assert "matrix" in exp_data["confusion_matrix"]


@pytest.mark.asyncio
async def test_classification_experiment_random_forest(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "RF Classif Proj"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("churn.csv", synthetic_classification_csv_bytes, "text/csv")}
    ds_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = ds_res.json()["data"]["id"]

    exp_payload = {
        "dataset_id": dataset_id,
        "name": "Random Forest Churn Model",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges", "tenure", "contract"],
        "model_type": "random_forest_classifier",
        "model_parameters": {"n_estimators": 50, "max_depth": 5},
    }

    create_res = await async_client.post(f"/api/v1/projects/{project_id}/experiments", json=exp_payload)
    exp_id = create_res.json()["data"]["id"]

    run_res = await async_client.post(f"/api/v1/experiments/{exp_id}/run")
    assert run_res.status_code == 200
    assert run_res.json()["data"]["status"] == "completed"


@pytest.mark.asyncio
async def test_regression_experiment_linear_regression(
    async_client: AsyncClient,
    synthetic_regression_csv_bytes: bytes
):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Reg Proj"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("prices.csv", synthetic_regression_csv_bytes, "text/csv")}
    ds_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = ds_res.json()["data"]["id"]

    exp_payload = {
        "dataset_id": dataset_id,
        "name": "Linear Regression House Price",
        "problem_type": "regression",
        "target_column": "price",
        "feature_columns": ["bedrooms", "sqft", "location"],
        "model_type": "linear_regression",
        "model_parameters": {}
    }

    create_res = await async_client.post(f"/api/v1/projects/{project_id}/experiments", json=exp_payload)
    exp_id = create_res.json()["data"]["id"]

    run_res = await async_client.post(f"/api/v1/experiments/{exp_id}/run")
    assert run_res.status_code == 200
    exp_data = run_res.json()["data"]
    assert exp_data["status"] == "completed"
    assert "mae" in exp_data["metrics"]
    assert "rmse" in exp_data["metrics"]
    assert "r2_score" in exp_data["metrics"]
    assert exp_data["confusion_matrix"] is None


@pytest.mark.asyncio
async def test_reproducibility_numerical_tolerance(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    proj_res = await async_client.post("/api/v1/projects", json={"name": "Reproduce Proj"})
    project_id = proj_res.json()["data"]["id"]

    files = {"file": ("churn.csv", synthetic_classification_csv_bytes, "text/csv")}
    ds_res = await async_client.post(f"/api/v1/projects/{project_id}/datasets", files=files)
    dataset_id = ds_res.json()["data"]["id"]

    exp_payload = {
        "dataset_id": dataset_id,
        "name": "Reproducible RF Model",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges", "tenure", "contract"],
        "model_type": "random_forest_classifier",
        "model_parameters": {"n_estimators": 20, "random_state": 42},
        "preprocessing_config": {"test_size": 0.20, "random_state": 42}
    }

    create_1 = await async_client.post(f"/api/v1/projects/{project_id}/experiments", json=exp_payload)
    exp_id_1 = create_1.json()["data"]["id"]
    run_1 = await async_client.post(f"/api/v1/experiments/{exp_id_1}/run")
    metrics_1 = run_1.json()["data"]["metrics"]

    run_2 = await async_client.post(f"/api/v1/experiments/{exp_id_1}/run")
    metrics_2 = run_2.json()["data"]["metrics"]

    assert math.isclose(metrics_1["accuracy"], metrics_2["accuracy"], rel_tol=1e-5, abs_tol=1e-5)
    assert math.isclose(metrics_1["f1_score"], metrics_2["f1_score"], rel_tol=1e-5, abs_tol=1e-5)


@pytest.mark.asyncio
async def test_validation_cross_project_dataset_rejected(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    p1 = await async_client.post("/api/v1/projects", json={"name": "Project 1"})
    p1_id = p1.json()["data"]["id"]
    files = {"file": ("c.csv", synthetic_classification_csv_bytes, "text/csv")}
    d1 = await async_client.post(f"/api/v1/projects/{p1_id}/datasets", files=files)
    d1_id = d1.json()["data"]["id"]

    p2 = await async_client.post("/api/v1/projects", json={"name": "Project 2"})
    p2_id = p2.json()["data"]["id"]

    exp_payload = {
        "dataset_id": d1_id,
        "name": "Cross Project Exp",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges"],
        "model_type": "logistic_regression"
    }

    res = await async_client.post(f"/api/v1/projects/{p2_id}/experiments", json=exp_payload)
    assert res.status_code == 400
    assert "does not belong to the specified project" in res.json()["detail"].lower()


@pytest.mark.asyncio
async def test_validation_target_in_features_rejected(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    p1 = await async_client.post("/api/v1/projects", json={"name": "Target Feature Proj"})
    p1_id = p1.json()["data"]["id"]
    files = {"file": ("c.csv", synthetic_classification_csv_bytes, "text/csv")}
    d1 = await async_client.post(f"/api/v1/projects/{p1_id}/datasets", files=files)
    d1_id = d1.json()["data"]["id"]

    exp_payload = {
        "dataset_id": d1_id,
        "name": "Target In Feature Exp",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges", "churn"],
        "model_type": "logistic_regression"
    }

    res = await async_client.post(f"/api/v1/projects/{p1_id}/experiments", json=exp_payload)
    assert res.status_code == 400
    assert "cannot be included in feature columns" in res.json()["detail"].lower()


@pytest.mark.asyncio
async def test_validation_invalid_model_type_rejected(
    async_client: AsyncClient,
    synthetic_classification_csv_bytes: bytes
):
    p1 = await async_client.post("/api/v1/projects", json={"name": "Model Type Proj"})
    p1_id = p1.json()["data"]["id"]
    files = {"file": ("c.csv", synthetic_classification_csv_bytes, "text/csv")}
    d1 = await async_client.post(f"/api/v1/projects/{p1_id}/datasets", files=files)
    d1_id = d1.json()["data"]["id"]

    exp_payload = {
        "dataset_id": d1_id,
        "name": "Invalid Model Exp",
        "problem_type": "classification",
        "target_column": "churn",
        "feature_columns": ["monthly_charges"],
        "model_type": "unsupported_custom_nn"
    }

    create_res = await async_client.post(f"/api/v1/projects/{p1_id}/experiments", json=exp_payload)
    exp_id = create_res.json()["data"]["id"]

    run_res = await async_client.post(f"/api/v1/experiments/{exp_id}/run")
    assert run_res.status_code == 200
    assert run_res.json()["data"]["status"] == "failed"
    assert "invalid model_type" in run_res.json()["data"]["error_message"].lower()
