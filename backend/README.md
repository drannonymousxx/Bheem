# Bheem Backend Service

RESTful API backend for Bheem built with Python 3.11+, FastAPI, Pydantic v2, and PyMongo (`pymongo.AsyncMongoClient`).

## Requirements

- Python 3.11+
- MongoDB instance (local or MongoDB Atlas)

## Setup & Running

1. **Create Virtual Environment**:
   ```bash
   cd backend
   python -m venv .venv
   # On Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # On Linux/macOS:
   source .venv/bin/activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Set `MONGODB_URI` and `MONGODB_DATABASE` according to your MongoDB deployment.

4. **Start Development Server**:
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

5. **API Documentation**:
   - Interactive Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## Running Tests

Ensure your MongoDB instance is running, then execute:
```bash
pytest
```
The test suite drops the configured test database before and after integration tests. Use a disposable MongoDB instance and a separate database ending in `_test`.

Bheem is a local, single-user workspace. Keep the frontend, backend, MongoDB, Qdrant, and Ollama private. Store provider credentials in the backend environment only. See [deployment security](../docs/deployment.md).
