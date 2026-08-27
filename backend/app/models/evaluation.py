from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from bson import ObjectId
from dataclasses import dataclass, field


@dataclass
class TestCaseResultModel:
    query: str
    ground_truth: Optional[str]
    generated_answer: str
    retrieved_contexts: List[str]
    faithfulness: float
    answer_relevance: float
    context_precision: float
    context_recall: float


@dataclass
class EvaluationModel:
    project_id: ObjectId
    name: str
    description: Optional[str]
    metrics: Dict[str, float]
    test_cases: List[Dict[str, Any]]
    id: Optional[ObjectId] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        d = {
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "metrics": self.metrics,
            "test_cases": self.test_cases,
            "created_at": self.created_at,
        }
        if self.id:
            d["_id"] = self.id
        return d
