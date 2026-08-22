# Bheem — REST API Specification

## Endpoints Implemented (Phases 2, 3 & 4)

### Health & System (`/api/v1`)
- `GET /api/v1/health`: API status (`200 OK`).
- `GET /api/v1/health/db`: MongoDB ping (`200 OK` or `503`).

### Projects (`/api/v1/projects`)
- `POST /api/v1/projects`: Create project (`201 Created`).
- `GET /api/v1/projects`: List projects (`200 OK`).
- `GET /api/v1/projects/{project_id}`: Get project details (`200 OK`).
- `PATCH /api/v1/projects/{project_id}`: Update project (`200 OK`).
- `DELETE /api/v1/projects/{project_id}`: Delete project (`200 OK`).

### Datasets (`/api/v1`)
- `POST /api/v1/projects/{project_id}/datasets`: Upload dataset (`201 Created`).
- `GET /api/v1/projects/{project_id}/datasets`: List project datasets (`200 OK`).
- `GET /api/v1/datasets/{dataset_id}`: Get dataset metadata (`200 OK`).
- `GET /api/v1/datasets/{dataset_id}/profile`: Get schema profile (`200 OK`).
- `DELETE /api/v1/datasets/{dataset_id}`: Delete dataset (`200 OK`).

### Experiments (`/api/v1`) — Phase 4
- `POST /api/v1/projects/{project_id}/experiments`: Create experiment payload (`201 Created`).
- `GET /api/v1/projects/{project_id}/experiments`: List project experiments (`200 OK`).
- `GET /api/v1/experiments/{experiment_id}`: Get experiment details (`200 OK`).
- `POST /api/v1/experiments/{experiment_id}/run`: Execute synchronous model training run (`200 OK`).
- `PATCH /api/v1/experiments/{experiment_id}`: Update experiment metadata (`200 OK`).
- `DELETE /api/v1/experiments/{experiment_id}`: Delete experiment (`200 OK`).
