from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_session
from app.api.schemas import FeedbackResponse
from app.infrastructure.db.repositories import SqlFeedbackRepo

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.get("", response_model=list[FeedbackResponse])
def list_feedback(session: Session = Depends(get_session), limit: int = 20) -> list[FeedbackResponse]:
    feedback = SqlFeedbackRepo(session).list_recent(limit)
    return [FeedbackResponse.from_domain(item) for item in feedback]
