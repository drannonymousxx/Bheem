# Bheem — Future Mobile Integration

## Mobile Architecture Plan (Future Scope)

While Bheem is currently a desktop/web-first application, the system architecture explicitly decouples the frontend client from backend service logic.

## Decoupled Architecture Blueprint

```
                     ┌───────────────────────────┐
                     │   FastAPI REST Backend    │
                     │  (App logic & Data/ML/RAG)│
                     └─────────────┬─────────────┘
                                   │
              ┌────────────────────┴────────────────────┐
              ▼                                         ▼
┌───────────────────────────┐             ┌───────────────────────────┐
│     Next.js Web Client    │             │   Future Mobile Client    │
│  (Desktop-First Workspace)│             │ (Flutter or React Native) │
└───────────────────────────┘             └───────────────────────────┘
```

## Implementation Guarantees

1. **Shared REST API**: The future mobile application (built using Flutter or React Native) will consume the exact same `/api/v1` REST endpoints.
2. **Reusable Authentication**: JWT-based authentication works uniformly across web browsers and native mobile HTTP clients.
3. **No Mobile Code in Core Backend**: FastAPI route handlers, database schemas, ML models, and RAG pipelines contain zero frontend-specific dependencies.
4. **Mobile Scope Boundaries**: Mobile development is out-of-scope for the current implementation phases and will only be tackled after the web application baseline is fully established.
