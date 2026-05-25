import httpx

from app.config import Settings
from app.domain.models import Article, DeliveryResult, ProcessedInsight
from app.infrastructure.publishers.teams_mock import TeamsMockPublisher


class TeamsWebhookPublisher:
    provider = "teams_webhook"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.payload_builder = TeamsMockPublisher()

    def publish(self, insight: ProcessedInsight, article: Article) -> DeliveryResult:
        payload = self.payload_builder.publish(insight, article).payload
        if not self.settings.teams_webhook_url:
            return DeliveryResult(ok=False, provider=self.provider, payload=payload, message="Teams webhook URL is missing")
        response = httpx.post(self.settings.teams_webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        return DeliveryResult(ok=True, provider=self.provider, payload=payload, message="Published to Teams webhook")
