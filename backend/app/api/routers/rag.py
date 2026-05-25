from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_session
from app.api.schemas import RagContextCreate, RagContextResponse
from app.domain.models import RagContext
from app.infrastructure.db.repositories import SqlRagContextRepo

router = APIRouter(prefix="/rag/context", tags=["rag"])


@router.get("", response_model=list[RagContextResponse])
def list_context(session: Session = Depends(get_session), limit: int = 50) -> list[RagContextResponse]:
    contexts = SqlRagContextRepo(session).list_active(limit=limit)
    return [RagContextResponse.from_domain(context) for context in contexts]


@router.post("", response_model=RagContextResponse)
def create_context(payload: RagContextCreate, session: Session = Depends(get_session)) -> RagContextResponse:
    context = SqlRagContextRepo(session).save(
        RagContext(kind=payload.kind, text=payload.text, active=payload.active)
    )
    return RagContextResponse.from_domain(context)
