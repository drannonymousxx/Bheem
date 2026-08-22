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
   uvicorn app.main:app --reload --port 8000
   ```

5. **API Documentation**:
   - Interactive Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## Running Tests

Ensure your MongoDB instance is running, then execute:
```bash
pytest
```
The test suite connects to `MONGODB_DATABASE_TEST` (defaults to `bheem_test`).
