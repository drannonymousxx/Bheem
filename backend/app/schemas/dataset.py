from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class NumericStats(BaseModel):
    min: Optional[float] = None
    max: Optional[float] = None
    mean: Optional[float] = None
    median: Optional[float] = None
    std: Optional[float] = None


class CategoricalFrequency(BaseModel):
    value: str
    count: int


class ColumnProfile(BaseModel):
    name: str
    data_type: str
    missing_count: int
    missing_percentage: float
    unique_count: int
    unique_percentage: float
    numeric_stats: Optional[NumericStats] = None
    top_values: Optional[List[CategoricalFrequency]] = None


class QualityIssue(BaseModel):
    type: str
    severity: str  # info, warning, error
    message: str
    location: str


class DatasetSummaryProfile(BaseModel):
    row_count: int
    column_count: int
    duplicate_rows: int
    duplicate_percentage: float
    total_missing_cells: int
    missing_percentage: float
    quality_score: float
    quality_rating: str  # Excellent, Good, Fair, Poor
    issues: List[QualityIssue] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class DatasetProfileResponse(BaseModel):
    dataset_id: str
    summary: DatasetSummaryProfile
    columns: List[ColumnProfile]


class DatasetResponse(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str] = None
    original_filename: str
    file_type: str
    file_size: int
    status: str  # uploaded, processing, ready, failed
    error_message: Optional[str] = None
    row_count: int
    column_count: int
    profile_summary: Optional[DatasetSummaryProfile] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DatasetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
