# Bheem — Deployment Architecture

## Deployment Strategy

Bheem is designed for local desktop development and containerized multi-service deployment.

## Containerization (Docker & Docker Compose)

The production build runs three primary service containers:

1. **`frontend`**: Next.js Node.js server container.
2. **`backend`**: FastAPI Uvicorn container running Python 3.11+.
3. **`mongodb`**: MongoDB official container with persistent volume mounts.
4. **`qdrant`**: Qdrant vector database container (introduced in Phase 5).

## Sample Docker Compose Topology

```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:latest
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongodb:27017
      - DATABASE_NAME=bheem_db
    depends_on:
      - mongodb

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
    depends_on:
      - backend

volumes:
  mongo_data:
```
