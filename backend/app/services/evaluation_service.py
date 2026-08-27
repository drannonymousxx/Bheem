import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple, Optional
from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.models.evaluation import EvaluationModel
from app.repositories.evaluation_repository import EvaluationRepository
from app.repositories.project_repository import ProjectRepository
from app.services.rag_service import RAGService
from app.schemas.evaluation import (
    EvaluationRunRequest,
    EvaluationResponse,
    EvaluationMetrics,
    TestCaseResult,
)

STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "and", "or",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "it", "this", "that", "these", "those", "what", "which", "who", "whom",
    "how", "why", "where", "when", "by", "from", "as", "into", "through", "about"
}


class EvaluationService:
    def __init__(self, db: AsyncDatabase, rag_service: Optional[RAGService] = None):
        self.db = db
        self.eval_repo = EvaluationRepository(db)
        self.project_repo = ProjectRepository(db)
        self.rag_service = rag_service

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        if not text:
            return []
        return [w.lower() for w in re.findall(r"\w+", text) if w.lower() not in STOPWORDS]

    @classmethod
    def compute_faithfulness(cls, answer: str, contexts: List[str]) -> float:
        """Percentage of answer sentences grounded in retrieved contexts."""
        if not answer or not answer.strip():
            return 1.0
        sentences = [s.strip() for s in re.split(r"[.!?]+", answer) if s.strip()]
        if not sentences:
            return 1.0

        full_context_text = " ".join(contexts).lower()
        context_tokens = set(re.findall(r"\w+", full_context_text))

        grounded_count = 0
        for sentence in sentences:
            s_tokens = cls._tokenize(sentence)
            if not s_tokens:
                grounded_count += 1
                continue
            matched = sum(1 for t in s_tokens if t in context_tokens)
            if matched / len(s_tokens) >= 0.5:
                grounded_count += 1

        return round(grounded_count / len(sentences), 4)

    @classmethod
    def compute_answer_relevance(cls, query: str, answer: str) -> float:
        """Query term overlap ratio in generated answer."""
        q_tokens = set(cls._tokenize(query))
        if not q_tokens:
            return 1.0
        ans_tokens = set(cls._tokenize(answer))
        if not ans_tokens:
            return 0.0
        matched = q_tokens.intersection(ans_tokens)
        return round(len(matched) / len(q_tokens), 4)

    @classmethod
    def compute_context_precision(cls, query: str, ground_truth: Optional[str], contexts: List[str]) -> float:
        """Rank-weighted precision of relevant chunks."""
        if not contexts:
            return 0.0

        ref_tokens = set(cls._tokenize(ground_truth or query))
        if not ref_tokens:
            return 1.0

        precisions = []
        relevant_count = 0
        for i, ctx in enumerate(contexts, 1):
            ctx_tokens = set(cls._tokenize(ctx))
            is_relevant = len(ref_tokens.intersection(ctx_tokens)) > 0
            if is_relevant:
                relevant_count += 1
                precisions.append(relevant_count / i)

        if relevant_count == 0:
            return 0.0
        return round(sum(precisions) / relevant_count, 4)

    @classmethod
    def compute_context_recall(cls, ground_truth: Optional[str], query: str, contexts: List[str]) -> float:
        """Ground truth term coverage in contexts."""
        gt_tokens = set(cls._tokenize(ground_truth or query))
        if not gt_tokens:
            return 1.0
        ctx_tokens = set(cls._tokenize(" ".join(contexts)))
        matched = gt_tokens.intersection(ctx_tokens)
        return round(len(matched) / len(gt_tokens), 4)

    async def run_evaluation(self, project_id_str: str, payload: EvaluationRunRequest) -> EvaluationResponse:
        if not ObjectId.is_valid(project_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

        p_oid = ObjectId(project_id_str)
        project = await self.project_repo.get_by_id(p_oid)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Project '{project_id_str}' not found.")

        test_results: List[Dict[str, Any]] = []
        faithfulness_scores = []
        relevance_scores = []
        precision_scores = []
        recall_scores = []

        for tc in payload.test_cases:
            answer = tc.generated_answer
            contexts = tc.retrieved_contexts or []

            # If answer or contexts missing, attempt to run RAG search/ask if service available
            if (not answer or not contexts) and self.rag_service:
                try:
                    if not contexts:
                        ret_res = await self.rag_service.search(project_id_str, tc.query, top_k=5)
                        contexts = [c.text for c in ret_res.chunks]

                    if not answer:
                        rag_res = await self.rag_service.ask(project_id_str, tc.query)
                        answer = rag_res.assistant_message.content
                except Exception:
                    answer = answer or "No answer generated."

            answer = answer or "N/A"

            f_score = self.compute_faithfulness(answer, contexts)
            r_score = self.compute_answer_relevance(tc.query, answer)
            p_score = self.compute_context_precision(tc.query, tc.ground_truth, contexts)
            rec_score = self.compute_context_recall(tc.ground_truth, tc.query, contexts)

            faithfulness_scores.append(f_score)
            relevance_scores.append(r_score)
            precision_scores.append(p_score)
            recall_scores.append(rec_score)

            test_results.append({
                "query": tc.query,
                "ground_truth": tc.ground_truth,
                "generated_answer": answer,
                "retrieved_contexts": contexts,
                "faithfulness": f_score,
                "answer_relevance": r_score,
                "context_precision": p_score,
                "context_recall": rec_score,
            })

        avg_f = round(sum(faithfulness_scores) / len(faithfulness_scores), 4)
        avg_r = round(sum(relevance_scores) / len(relevance_scores), 4)
        avg_p = round(sum(precision_scores) / len(precision_scores), 4)
        avg_rec = round(sum(recall_scores) / len(recall_scores), 4)
        overall = round((avg_f + avg_r + avg_p + avg_rec) / 4.0, 4)

        metrics_dict = {
            "faithfulness": avg_f,
            "answer_relevance": avg_r,
            "context_precision": avg_p,
            "context_recall": avg_rec,
            "overall_score": overall,
        }

        now = datetime.now(timezone.utc)
        eval_model = EvaluationModel(
            project_id=p_oid,
            name=payload.name.strip(),
            description=payload.description,
            metrics=metrics_dict,
            test_cases=test_results,
            created_at=now,
        )

        doc = await self.eval_repo.create(eval_model.to_dict())

        return EvaluationResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            name=doc["name"],
            description=doc.get("description"),
            metrics=EvaluationMetrics(**doc["metrics"]),
            test_cases=[TestCaseResult(**tc) for tc in doc["test_cases"]],
            created_at=doc["created_at"],
        )

    async def list_project_evaluations(self, project_id_str: str, skip: int = 0, limit: int = 100) -> List[EvaluationResponse]:
        if not ObjectId.is_valid(project_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid project ID format.")

        p_oid = ObjectId(project_id_str)
        project = await self.project_repo.get_by_id(p_oid)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Project '{project_id_str}' not found.")

        docs = await self.eval_repo.list_by_project(p_oid, skip=skip, limit=limit)
        return [
            EvaluationResponse(
                id=str(d["_id"]),
                project_id=str(d["project_id"]),
                name=d["name"],
                description=d.get("description"),
                metrics=EvaluationMetrics(**d["metrics"]),
                test_cases=[TestCaseResult(**tc) for tc in d["test_cases"]],
                created_at=d["created_at"],
            )
            for d in docs
        ]

    async def get_evaluation(self, eval_id_str: str) -> EvaluationResponse:
        if not ObjectId.is_valid(eval_id_str):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid evaluation ID format.")

        doc = await self.eval_repo.get_by_id(ObjectId(eval_id_str))
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Evaluation '{eval_id_str}' not found.")

        return EvaluationResponse(
            id=str(doc["_id"]),
            project_id=str(doc["project_id"]),
            name=doc["name"],
            description=doc.get("description"),
            metrics=EvaluationMetrics(**doc["metrics"]),
            test_cases=[TestCaseResult(**tc) for tc in doc["test_cases"]],
            created_at=doc["created_at"],
        )
