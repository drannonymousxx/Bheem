# Project Revision History (Changelog)

## [0.4.0] - 2026-08-27

### Phase 4 — ML Pipeline + Experiment Tracking (Verified & Complete)

#### Verified & Fixed
- **MongoDB Event-Loop Lifecycle Fix**: Resolved `RuntimeError: Cannot use AsyncMongoClient in different event loop` by scoping PyMongo test fixtures to function level in `backend/tests/conftest.py`.
- **Full Backend Test Suite Execution**: 35 passed, 0 failed, 0 skipped against live Docker `mongo:7.0` container on port 27017.
- **Frontend Favicon & Windows Drive Build Fix**: Resolved Webpack `readlink EISDIR` error on Windows external drive volume by migrating `favicon.ico` to `public/` and introducing `patch-readlink.js` node preload script.
- **Frontend Production Build Verification**: `npm run build` completed successfully (14 static & dynamic pages compiled).
- **TypeScript Strict Compliance**: `npx tsc --noEmit` verified with 0 errors.

#### Added
- Added `scikit-learn` (v1.9.0) and `numpy` (v2.4.6) to `backend/requirements.txt`.
- Added `MAX_TRAINING_ROWS` safeguard configuration (default 50,000) to `backend/app/core/config.py`.
- Created `ExperimentModel` domain model and Pydantic v2 schemas (`ExperimentCreate`, `ExperimentUpdate`, `ExperimentResponse`, `ClassificationMetrics`, `RegressionMetrics`, `ConfusionMatrixData`).
- Created `ModelFactory` in `backend/app/services/ml/model_factory.py` with allowlist enforcement (`logistic_regression`, `random_forest_classifier`, `linear_regression`, `random_forest_regressor`) and hyperparameter validation.
- Created `PreprocessingPipelineBuilder` in `backend/app/services/ml/preprocessor.py` implementing `ColumnTransformer` (StandardScaler + OneHotEncoder with `handle_unknown="ignore"`) fitted strictly on `X_train` to eliminate data leakage.
- Created `Evaluator` in `backend/app/services/ml/evaluator.py` computing real scikit-learn metrics for Classification (Accuracy, Precision, Recall, F1 with `macro`/`binary` averaging, ROC-AUC `ovr`, N×N Confusion Matrix grid) and Regression (MAE, MSE, RMSE, R²).
- Created `MLTrainingService` in `backend/app/services/ml_training_service.py` handling dataset reading via `StorageService`, row limit safeguard, train/test split with `test_size` & `random_state`, classification stratification, model fitting, and metric evaluation.
- Created `ExperimentRepository` and `ExperimentService` managing lifecycle states (`created` -> `training` -> `completed` / `failed`), project/dataset ownership validation, and dataset `ready` status check.
- Created REST API endpoints in `backend/app/api/v1/experiments.py`:
  - `POST /api/v1/projects/{project_id}/experiments`
  - `GET /api/v1/projects/{project_id}/experiments`
  - `GET /api/v1/experiments/{experiment_id}`
  - `POST /api/v1/experiments/{experiment_id}/run`
  - `PATCH /api/v1/experiments/{experiment_id}`
  - `DELETE /api/v1/experiments/{experiment_id}`
- Extended `frontend/src/lib/api.ts` with Experiment API methods (`fetchProjectExperiments`, `createExperiment`, `runExperiment`, `fetchExperiment`, `deleteExperiment`).
- Updated Experiments Catalog UI (`/experiments`) with project/dataset selectors, 3-step experiment launcher wizard modal, status badges, and metric summary cards.
- Created Experiment Detail & Results UI (`/experiments/[id]`) displaying Classification cards, interactive N×N Confusion Matrix grid, Regression cards, and parameter configuration tables.
- Created test suite `backend/tests/test_experiments.py` with standalone unit tests and end-to-end integration tests verifying classification, regression, model allowlists, data leakage prevention, target validation, cross-project rejection, and 100% reproducible metrics within `1e-5` numerical tolerance.

## [0.3.0] - 2026-08-23
### Phase 3 — Dataset Management + Data Profiling

## [0.2.0] - 2026-08-23
### Phase 2 — FastAPI Backend + MongoDB Foundation

## [0.1.0] - 2026-08-22
### Architecture Consistency Audit & Documentation Reconciliation