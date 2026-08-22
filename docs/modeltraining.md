# Bheem — Model Training Architecture

## Execution Model (Phase 4 Implemented)

Model training in Phase 4 is executed synchronously via `POST /api/v1/experiments/{experiment_id}/run`.

## Safeguards & Limits

- **MAX_TRAINING_ROWS**: Configurable development limit (`50,000` rows by default). If a dataset exceeds this limit, the service returns HTTP 400 Bad Request explaining that large-scale training is beyond development limits.
- **Dataset Status Validation**: Experiments can only run against datasets with `status == "ready"`.
- **Project Ownership Enforcement**: The target dataset must belong to the project specified in the experiment (`dataset.project_id == experiment.project_id`).
- **Target & Feature Rules**: Target column must exist, cannot be null-only, and must be strictly excluded from feature columns.

## Status Lifecycle

```
created -> training -> completed (metrics + confusion matrix persisted)
                   └-> failed (safe error message recorded)
```

## Rerun Behavior

Calling `POST /api/v1/experiments/{experiment_id}/run` re-executes training using the stored experiment configuration and updates the document status to `completed` with updated metrics.
