from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_pipeline_service, get_session
from app.api.schemas import ManualArticleRequest, PipelineLogResponse, PipelineRunRecordResponse, PipelineRunResponse
from app.application.services import PipelineService
from app.infrastructure.db.repositories import SqlPipelineLogRepo

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.post("/run", response_model=PipelineRunResponse)
def run_pipeline(service: PipelineService = Depends(get_pipeline_service)) -> PipelineRunResponse:
    return PipelineRunResponse.from_domain(service.run())


@router.post("/run/manual", response_model=PipelineRunResponse)
def run_manual_article(
    request: ManualArticleRequest,
    service: PipelineService = Depends(get_pipeline_service),
) -> PipelineRunResponse:
    try:
        return PipelineRunResponse.from_domain(
            service.run_manual_article(
                source=request.source,
                url=request.url,
                title=request.title,
                content=request.content,
                lang=request.lang,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/run/prompt-injection-demo", response_model=PipelineRunResponse)
def run_prompt_injection_demo(service: PipelineService = Depends(get_pipeline_service)) -> PipelineRunResponse:
    return PipelineRunResponse.from_domain(service.run_prompt_injection_demo())


@router.get("/runs", response_model=list[PipelineRunRecordResponse])
def list_runs(session: Session = Depends(get_session), limit: int = 50) -> list[PipelineRunRecordResponse]:
    return [PipelineRunRecordResponse.from_domain(run) for run in SqlPipelineLogRepo(session).list_runs(limit)]


@router.get("/logs", response_model=list[PipelineLogResponse])
def list_logs(
    session: Session = Depends(get_session),
    run_id: int | None = None,
    limit: int = 100,
) -> list[PipelineLogResponse]:
    return [PipelineLogResponse.from_domain(log) for log in SqlPipelineLogRepo(session).list_logs(run_id, limit)]
