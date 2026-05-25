from app.domain.models import FeedbackRecord
from app.domain.ports import FeedbackRepo


class FeedbackService:
    def __init__(self, feedback_repo: FeedbackRepo) -> None:
        self.feedback_repo = feedback_repo

    def record(
        self,
        action: str,
        insight_id: int | None = None,
        reviewer: str | None = None,
        notes: str | None = None,
        delta_signals: dict | None = None,
    ) -> FeedbackRecord:
        return self.feedback_repo.save(
            FeedbackRecord(
                insight_id=insight_id,
                action=action,
                reviewer=reviewer,
                notes=notes,
                delta_signals=delta_signals or {},
            )
        )

    def list_recent(self, limit: int = 20) -> list[FeedbackRecord]:
        return self.feedback_repo.list_recent(limit)
