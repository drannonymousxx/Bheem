# Bheem — Security Architecture

## ML Pipeline & Execution Security (Phase 4 Implemented)

- **Model Allowlist Enforcement**: `ModelFactory` enforces strict allowlists (`logistic_regression`, `random_forest_classifier`, `linear_regression`, `random_forest_regressor`). User input can NEVER trigger execution of arbitrary Python class import paths or untrusted code strings.
- **Input & Parameter Validation**: Validates target column existence, feature column lists, hyperparameter bounds (e.g. `C > 0`, `n_estimators > 0`), and problem type compatibility before sklearn constructor calls.
- **Dataset Safeguard Limits**: Enforces `MAX_TRAINING_ROWS` (default 50,000) to prevent memory exhaustion or server freeze during training.
- **Cross-Project Isolation**: Enforces `dataset.project_id == experiment.project_id`. Prevents unauthorized training across project boundaries.
