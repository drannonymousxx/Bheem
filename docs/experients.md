# Bheem — Experiment Tracking Specification

## Overview

The Experiment Tracking module logs training iterations, model hyperparameter configurations, preprocessing parameters, evaluation metrics, and confusion matrix data into MongoDB.

## Logged Properties per Experiment Run

- **Experiment Identification**: `id`, `project_id`, `dataset_id`, `name`, `description`.
- **Problem Configuration**: `problem_type` (`classification` or `regression`), `target_column`, `feature_columns`.
- **Model Parameters**: `model_type` (`logistic_regression`, `random_forest_classifier`, `linear_regression`, `random_forest_regressor`), `model_parameters` (dict of `C`, `n_estimators`, `max_depth`, `random_state`).
- **Preprocessing Configuration**: `test_size`, `random_state`, `averaging_strategy`.
- **Status & Diagnostics**: `status` (`created`, `training`, `completed`, `failed`), `error_message`.
- **Evaluation Metrics**:
  - Classification: `accuracy`, `precision`, `recall`, `f1_score`, `roc_auc`.
  - Regression: `mae`, `mse`, `rmse`, `r2_score`.
- **Confusion Matrix**: `labels` (array of class names) and `matrix` (2D grid array).

## UI View

The Next.js Experiments screen (`/experiments`) provides:
- Experiment configuration wizard modal (dataset selection, dynamic column schema, problem type toggle, model selection, hyperparameter tuning).
- Metric summaries (Accuracy, F1, ROC-AUC for classification; R², RMSE for regression).
- Experiment detail page (`/experiments/[id]`) with metric cards, interactive N×N Confusion Matrix grid, and hyperparameter tables.
