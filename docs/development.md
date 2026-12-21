# Bheem — Developer Setup Guide

## Running Phase 4 ML Environment

### 1. Start MongoDB
Ensure MongoDB is running locally at `mongodb://localhost:27017`.

### 2. Start Backend (FastAPI)
```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Start Frontend (Next.js)
```bash
cd frontend
npm run dev
```

### 4. Run Automated Backend Tests

Use a disposable MongoDB instance and a separate `MONGODB_DATABASE_TEST` database ending in `_test`. Integration tests drop that database.
```bash
cd backend
python -m pytest -v
```

### 5. Run Frontend Typecheck & Build
```bash
cd frontend
npx tsc --noEmit
npm run build
```
