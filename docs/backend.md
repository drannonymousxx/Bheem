# Bheem — Backend Architecture

## Installed Component Versions

| Component | Technology | Version |
| :--- | :--- | :--- |
| **Language** | Python | `3.14.0` |
| **API Framework** | FastAPI | `0.141.1` |
| **Database Driver** | PyMongo (`AsyncMongoClient`) | `4.17.0` |
| **Machine Learning Engine** | Scikit-Learn | `1.9.0` |
| **Numerical Processing** | NumPy | `2.4.6` |
| **Data Engine (Primary)** | Polars | `1.43.2` |
| **Data Engine (Fallback)** | Pandas / PyArrow | `3.0.5` / `25.0.1` |

## ML Architecture Layers

```
API Router (/api/v1/experiments)
       ↓
ExperimentService
       ↓
MLTrainingService
  ├── DatasetLoader
  ├── PreprocessingPipelineBuilder
  ├── ModelFactory
  └── Evaluator
       ↓
ExperimentRepository
       ↓
MongoDB
```
