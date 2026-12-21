# Bheem deployment

Bheem is a single-user local workspace. Run the frontend and API on loopback and keep storage and databases private. The application requires added authentication, authorization, TLS, and resource isolation for an Internet-facing deployment.

## Local services

Use the setup instructions in the [backend README](../backend/README.md) and [developer guide](development.md). The frontend listens on 127.0.0.1 by default. For the API, start Uvicorn with `--host 127.0.0.1`.

| Service | Local address |
| --- | --- |
| Frontend | `http://localhost:3000` |
| Backend | `http://localhost:8000` |
| MongoDB | `mongodb://localhost:27017` |
| Qdrant | `http://localhost:6333` |
| Ollama | `http://localhost:11434` |

If running the databases in containers, publish ports on 127.0.0.1 only (for example, `127.0.0.1:27017:27017` and `127.0.0.1:6333:6333`), or omit host port mappings when services use a private container network. Use maintained, pinned image versions. The backend environment accepts `MONGODB_URI`, `MONGODB_DATABASE`, and `QDRANT_URL`. Set `NEXT_PUBLIC_API_URL` before building the frontend if the API address changes; this value is visible in the browser.

Configure `ALLOWED_HOSTS` and `CORS_ORIGINS` with the exact private hosts and browser origins. Never grant arbitrary origins or public access to MongoDB, Qdrant, or Ollama. Keep the backend `.env` file private. With an external LLM, selected excerpts and prompts leave the local workspace, so use a trusted provider and HTTPS. Choose local Ollama when using confidential data.
