from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TestCaseInput(BaseModel):
    query: str = Field(..., min_length=1, description="Evaluation user query")
    ground_truth: Optional[str] = Field(None, description="Expected ground-truth answer or fact")
    generated_answer: Optional[str] = Field(None, description="Pre-generated LLM answer (optional)")
    retrieved_contexts: Optional[List[str]] = Field(default_factory=list, description="Retrieved context chunks")


class EvaluationRunRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Benchmark run name")
    description: Optional[str] = Field(None, max_length=500)
    test_cases: List[TestCaseInput] = Field(..., min_length=1, description="List of test cases to evaluate")



class TestCaseResult(BaseModel):
    query: str
    ground_truth: Optional[str]
    generated_answer: str
    retrieved_contexts: List[str]
    faithfulness: float
    answer_relevance: float
    context_precision: float
    context_recall: float


class EvaluationMetrics(BaseModel):
    faithfulness: float
    answer_relevance: float
    context_precision: float
    context_recall: float
    overall_score: float


class EvaluationResponse(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str]
    metrics: EvaluationMetrics
    test_cases: List[TestCaseResult]
    created_at: datetime
