from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field


class ModelRegisterRequest(BaseModel):
    experiment_id: str = Field(..., description="Completed experiment ID to register as a versioned model")
    name: str = Field(..., min_length=1, max_length=100, description="Registry model name")
    description: Optional[str] = Field(None, max_length=500)


class ModelPredictRequest(BaseModel):
    inputs: List[Dict[str, Any]] = Field(..., min_length=1, description="List of feature dicts for real-time inference")



class ModelPredictResponse(BaseModel):
    model_id: str
    model_name: str
    version: str
    problem_type: str
    predictions: List[Union[float, int, str]]
    probabilities: Optional[List[List[float]]] = None


class RegisteredModelResponse(BaseModel):
    id: str
    project_id: str
    experiment_id: str
    name: str
    version: str
    description: Optional[str]
    problem_type: str
    model_type: str
    target_column: str
    feature_columns: List[str]
    metrics: Dict[str, Any]
    artifact_path: str
    file_size: int
    created_at: datetime
