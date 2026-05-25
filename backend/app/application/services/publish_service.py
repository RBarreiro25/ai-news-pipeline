from app.domain.models import DeliveryResult, InsightStatus
from app.domain.ports import ArticleRepo, InsightRepo, Publisher


class PublishService:
    def __init__(self, insight_repo: InsightRepo, article_repo: ArticleRepo, publisher: Publisher) -> None:
        self.insight_repo = insight_repo
        self.article_repo = article_repo
        self.publisher = publisher

    def publish(self, insight_id: int) -> DeliveryResult:
        insight = self.insight_repo.get(insight_id)
        if insight is None:
            raise ValueError(f"Insight {insight_id} not found")
        article = self.article_repo.get(insight.article_id)
        if article is None:
            raise ValueError(f"Article {insight.article_id} not found")

        result = self.publisher.publish(insight, article)
        if result.ok:
            insight.status = InsightStatus.PUBLISHED
            insight.teams_message_payload = result.payload
            self.insight_repo.update(insight)
        return result
