# Bheem — Machine Learning Pipeline Architecture

## Supervised ML Engine (Phase 4 Implemented)

The Machine Learning engine enables users to train, evaluate, and track supervised classification and regression models directly on ingested datasets (`.csv` and `.parquet`).

## Allowlisted Model Support

- **Classification**:
  - `logistic_regression`: Logistic Regression (`C`, `max_iter`, `solver="lbfgs"`).
  - `random_forest_classifier`: Random Forest Classifier (`n_estimators`, `max_depth`, `random_state`).
- **Regression**:
  - `linear_regression`: Ordinary Least Squares Linear Regression.
  - `random_forest_regressor`: Random Forest Regressor (`n_estimators`, `max_depth`, `random_state`).

## Pipeline Architecture & Separation of Concerns

```
API Route (/api/v1/experiments/{id}/run)
       ↓
ExperimentService
       ↓
MLTrainingService
  ├── DatasetLoader (reads CSV/Parquet from LocalStorageService via Polars/Pandas)
  ├── PreprocessingPipelineBuilder (ColumnTransformer: SimpleImputer + StandardScaler / OneHotEncoder)
  ├── ModelFactory (validates allowlisted models & hyperparameter bounds)
  └── Evaluator (scikit-learn real metric calculations & confusion matrix)
       ↓
ExperimentRepository
       ↓
MongoDB ("experiments" collection)
```

## Data Protection & Zero Data Leakage Policy

1. **Original Dataset Safety**: Uploaded source files are strictly read-only.
2. **No Data Leakage**: Preprocessing pipelines (`ColumnTransformer` with imputers, `StandardScaler`, and `OneHotEncoder(handle_unknown="ignore")`) are fitted strictly on `X_train`. The test set `X_test` is transformed using only training set statistics.
3. **Reproducibility**: Train/Test splits (`test_size=0.20`, default `random_state=42`) use explicit random seeds. Running identical experiment configurations yields reproducible metrics within numerical tolerance (`math.isclose(a, b, rel_tol=1e-5)`).

## Metric Calculation Specifications

- **Classification**:
  - `accuracy`: `accuracy_score(y_test, y_pred)`
  - `precision`: `precision_score(y_test, y_pred, average="macro" / "binary")`
  - `recall`: `recall_score(y_test, y_pred, average="macro" / "binary")`
  - `f1_score`: `f1_score(y_test, y_pred, average="macro" / "binary")`
  - `roc_auc`: Binary (`roc_auc_score(y_test, y_prob)`) / Multiclass (`ovr`). If not calculable, returns `null`.
  - `confusion_matrix`: N×N matrix with class labels (`labels` and 2D `matrix`).
- **Regression**:
  - `mae`: Mean Absolute Error
  - `mse`: Mean Squared Error
  - `rmse`: Root Mean Squared Error (`sqrt(mse)`)
  - `r2_score`: R² Coefficient of Determination
