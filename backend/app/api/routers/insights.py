from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_pipeline_service, get_review_service, get_session
from app.api.schemas import (
    ArticleResponse,
    InsightDetailResponse,
    InsightEditRequest,
    InsightResponse,
    PipelineRunResponse,
    ReviewDecisionRequest,
)
from app.application.services import PipelineService, ReviewService
from app.infrastructure.db.repositories import SqlArticleRepo, SqlInsightRepo

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/pending", response_model=list[InsightResponse])
def list_pending(session: Session = Depends(get_session), limit: int = 50) -> list[InsightResponse]:
    insights = SqlInsightRepo(session).list_pending(limit)
    return [InsightResponse.from_domain(insight) for insight in insights]


@router.get("/{insight_id}", response_model=InsightDetailResponse)
def get_insight(insight_id: int, session: Session = Depends(get_session)) -> InsightDetailResponse:
    insight_repo = SqlInsightRepo(session)
    article_repo = SqlArticleRepo(session)
    insight = insight_repo.get(insight_id)
    if insight is None:
        raise HTTPException(status_code=404, detail="Insight not found")
    article = article_repo.get(insight.article_id)
    return InsightDetailResponse(
        insight=InsightResponse.from_domain(insight),
        article=ArticleResponse.from_domain(article) if article else None,
    )


@router.post("/{insight_id}/approve", response_model=InsightResponse)
def approve_insight(
    insight_id: int,
    request: ReviewDecisionRequest,
    service: ReviewService = Depends(get_review_service),
) -> InsightResponse:
    try:
        return InsightResponse.from_domain(service.approve(insight_id, request.reviewer, request.publish))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{insight_id}/reject", response_model=InsightResponse)
def reject_insight(
    insight_id: int,
    request: ReviewDecisionRequest,
    service: ReviewService = Depends(get_review_service),
) -> InsightResponse:
    try:
        return InsightResponse.from_domain(service.reject(insight_id, request.reviewer, request.notes))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{insight_id}/edit", response_model=InsightResponse)
def edit_insight(
    insight_id: int,
    request: InsightEditRequest,
    service: ReviewService = Depends(get_review_service),
) -> InsightResponse:
    try:
        return InsightResponse.from_domain(service.edit(insight_id, request.edited_summary, request.reviewer))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{insight_id}/reprocess", response_model=PipelineRunResponse)
def reprocess_insight(
    insight_id: int,
    session: Session = Depends(get_session),
    service: PipelineService = Depends(get_pipeline_service),
) -> PipelineRunResponse:
    insight = SqlInsightRepo(session).get(insight_id)
    if insight is None:
        raise HTTPException(status_code=404, detail="Insight not found")
    try:
        return PipelineRunResponse.from_domain(service.reprocess_article(insight.article_id))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
