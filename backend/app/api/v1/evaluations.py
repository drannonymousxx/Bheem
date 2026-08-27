from typing import List
from fastapi import APIRouter, Depends, Query, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.database import get_db
from app.schemas.project import StandardResponse
from app.schemas.evaluation import EvaluationRunRequest, EvaluationResponse
from app.services.evaluation_service import EvaluationService
from app.services.rag_service import RAGService
from app.api.v1.rag import get_rag_service

router = APIRouter(tags=["RAG Evaluations"])


def get_evaluation_service(
    db: AsyncDatabase = Depends(get_db),
    rag_service: RAGService = Depends(get_rag_service),
) -> EvaluationService:
    return EvaluationService(db=db, rag_service=rag_service)


@router.post(
    "/projects/{project_id}/evaluations/run",
    response_model=StandardResponse[EvaluationResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Execute RAG quality & retrieval benchmark test suite",
)
async def run_evaluation(
    project_id: str,
    payload: EvaluationRunRequest,
    service: EvaluationService = Depends(get_evaluation_service),
):
    res = await service.run_evaluation(project_id, payload)
    return StandardResponse(data=res, message="RAG benchmark evaluation completed successfully")


@router.get(
    "/projects/{project_id}/evaluations",
    response_model=StandardResponse[List[EvaluationResponse]],
    status_code=status.HTTP_200_OK,
    summary="List RAG evaluation benchmark runs for a project",
)
async def list_evaluations(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: EvaluationService = Depends(get_evaluation_service),
):
    res = await service.list_project_evaluations(project_id, skip=skip, limit=limit)
    return StandardResponse(data=res, message="Project evaluations retrieved successfully")


@router.get(
    "/evaluations/{eval_id}",
    response_model=StandardResponse[EvaluationResponse],
    status_code=status.HTTP_200_OK,
    summary="Get details of a RAG evaluation run",
)
async def get_evaluation(
    eval_id: str,
    service: EvaluationService = Depends(get_evaluation_service),
):
    res = await service.get_evaluation(eval_id)
    return StandardResponse(data=res, message="Evaluation detail retrieved successfully")
