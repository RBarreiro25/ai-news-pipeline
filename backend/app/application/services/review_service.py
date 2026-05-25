from datetime import UTC, datetime

from app.application.services.feedback_service import FeedbackService
from app.application.services.publish_service import PublishService
from app.domain.models import InsightStatus, ProcessedInsight
from app.domain.ports import InsightRepo


class ReviewService:
    def __init__(
        self,
        insight_repo: InsightRepo,
        feedback_service: FeedbackService,
        publish_service: PublishService,
    ) -> None:
        self.insight_repo = insight_repo
        self.feedback_service = feedback_service
        self.publish_service = publish_service

    def approve(self, insight_id: int, reviewer: str | None = None, publish: bool = True) -> ProcessedInsight:
        insight = self._get(insight_id)
        insight.status = InsightStatus.APPROVED
        insight.reviewer = reviewer
        insight.decided_at = datetime.now(UTC)
        saved = self.insight_repo.update(insight)
        self.feedback_service.record("approved", insight_id, reviewer)
        if publish:
            self.publish_service.publish(insight_id)
            return self._get(insight_id)
        return saved

    def reject(self, insight_id: int, reviewer: str | None = None, notes: str | None = None) -> ProcessedInsight:
        insight = self._get(insight_id)
        insight.status = InsightStatus.REJECTED
        insight.reviewer = reviewer
        insight.decided_at = datetime.now(UTC)
        saved = self.insight_repo.update(insight)
        self.feedback_service.record("rejected", insight_id, reviewer, notes)
        return saved

    def edit(self, insight_id: int, edited_summary: str, reviewer: str | None = None) -> ProcessedInsight:
        insight = self._get(insight_id)
        insight.edited_summary = edited_summary
        insight.status = InsightStatus.EDITED
        insight.reviewer = reviewer
        insight.decided_at = datetime.now(UTC)
        saved = self.insight_repo.update(insight)
        self.feedback_service.record("edited", insight_id, reviewer, delta_signals={"edited_summary": edited_summary})
        return saved

    def _get(self, insight_id: int) -> ProcessedInsight:
        insight = self.insight_repo.get(insight_id)
        if insight is None:
            raise ValueError(f"Insight {insight_id} not found")
        return insight
