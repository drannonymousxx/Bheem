# Bheem — Database Architecture (MongoDB)

## MongoDB Strategy

MongoDB is the primary application database for Bheem, storing application entities, dataset profiling metadata, and ML experiment runs.

## Primary Collections & Schemas

### 1. `projects` (Phase 2)
### 2. `datasets` (Phase 3)
### 3. `experiments` (Phase 4 Implemented)
```json
{
  "_id": "ObjectId",
  "project_id": "ObjectId",
  "dataset_id": "ObjectId",
  "name": "Logistic Regression Churn Baseline",
  "description": "Baseline classification experiment",
  "problem_type": "classification", // classification or regression
  "target_column": "Churn",
  "feature_columns": ["MonthlyCharges", "tenure", "Contract"],
  "model_type": "logistic_regression", // logistic_regression, random_forest_classifier, linear_regression, random_forest_regressor
  "model_parameters": {
    "C": 1.0,
    "max_iter": 500
  },
  "preprocessing_config": {
    "test_size": 0.20,
    "random_state": 42,
    "averaging_strategy": "macro"
  },
  "status": "completed", // created, training, completed, failed
  "error_message": null,
  "metrics": {
    "accuracy": 0.8125,
    "precision": 0.7891,
    "recall": 0.7450,
    "f1_score": 0.7663,
    "roc_auc": 0.8584
  },
  "confusion_matrix": {
    "labels": ["No", "Yes"],
    "matrix": [[120, 15], [10, 55]]
  },
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```
