from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, ConfigDict


class ClassificationMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None


class RegressionMetrics(BaseModel):
    mae: float
    mse: float
    rmse: float
    r2_score: float


class ConfusionMatrixData(BaseModel):
    labels: List[str]
    matrix: List[List[int]]


class PreprocessingConfig(BaseModel):
    test_size: float = Field(0.20, ge=0.05, le=0.50, description="Test split fraction")
    random_state: int = Field(42, description="Random seed for reproducibility")
    averaging_strategy: str = Field("macro", description="Multiclass metric averaging strategy")


class ExperimentCreate(BaseModel):
    dataset_id: str = Field(..., description="ID of dataset to train model on")
    name: str = Field(..., min_length=1, max_length=100, description="Experiment run name")
    description: Optional[str] = Field(None, max_length=1000)
    problem_type: str = Field(..., description="ML Problem type: 'classification' or 'regression'")
    target_column: str = Field(..., min_length=1, description="Target prediction column name")
    feature_columns: List[str] = Field(..., min_length=1, description="Input feature column names")
    model_type: str = Field(..., description="Selected model algorithm")
    model_parameters: Dict[str, Any] = Field(default_factory=dict, description="Model hyperparameters")
    preprocessing_config: Optional[PreprocessingConfig] = None


class ExperimentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)


class ExperimentResponse(BaseModel):
    id: str
    project_id: str
    dataset_id: str
    name: str
    description: Optional[str] = None
    problem_type: str
    target_column: str
    feature_columns: List[str]
    model_type: str
    model_parameters: Dict[str, Any]
    preprocessing_config: PreprocessingConfig
    status: str  # created, training, completed, failed
    error_message: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    confusion_matrix: Optional[ConfusionMatrixData] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
