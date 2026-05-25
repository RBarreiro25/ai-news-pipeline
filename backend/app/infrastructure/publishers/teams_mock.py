from app.domain.models import Article, DeliveryResult, ProcessedInsight


class TeamsMockPublisher:
    provider = "teams_mock"

    def publish(self, insight: ProcessedInsight, article: Article) -> DeliveryResult:
        summary = insight.edited_summary or insight.summary
        payload = {
            "type": "message",
            "source": article.source,
            "title": article.title,
            "url": article.url,
            "summary": summary,
            "business_impact": insight.business_impact,
            "relevance_score": insight.relevance_score,
            "confidence_score": insight.confidence_score,
            "risk_flags": [flag.value for flag in insight.risk_flags],
        }
        return DeliveryResult(ok=True, provider=self.provider, payload=payload, message="Mock Teams payload stored")
