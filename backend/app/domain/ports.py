from collections.abc import Iterable, Sequence
from typing import Protocol

from app.domain.models import (
    AIAnalysis,
    Article,
    DeliveryResult,
    FeedbackRecord,
    PipelineLogRecord,
    PipelineRunRecord,
    ProcessedInsight,
    RagContext,
)


class NewsSource(Protocol):
    def fetch(self) -> list[Article]: ...


class LLMProvider(Protocol):
    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]: ...

    def analyze_article(
        self,
        article: Article,
        rag_context: Sequence[RagContext],
        feedback: Sequence[FeedbackRecord],
    ) -> AIAnalysis: ...


class VectorStore(Protocol):
    def search_rag_context(self, embedding: Sequence[float], limit: int = 5) -> list[RagContext]: ...

    def has_similar_article(
        self,
        embedding: Sequence[float],
        threshold: float = 0.92,
        exclude_article_id: int | None = None,
    ) -> bool: ...


class Publisher(Protocol):
    def publish(self, insight: ProcessedInsight, article: Article) -> DeliveryResult: ...


class ArticleRepo(Protocol):
    def save(self, article: Article) -> Article: ...

    def get(self, article_id: int) -> Article | None: ...

    def get_by_url(self, url: str) -> Article | None: ...

    def get_by_normalized_title(self, normalized_title: str) -> Article | None: ...

    def list_recent(self, limit: int = 50) -> list[Article]: ...

    def update_status(self, article_id: int, status: str) -> None: ...


class InsightRepo(Protocol):
    def save(self, insight: ProcessedInsight) -> ProcessedInsight: ...

    def get(self, insight_id: int) -> ProcessedInsight | None: ...

    def list_pending(self, limit: int = 50) -> list[ProcessedInsight]: ...

    def update(self, insight: ProcessedInsight) -> ProcessedInsight: ...


class FeedbackRepo(Protocol):
    def save(self, feedback: FeedbackRecord) -> FeedbackRecord: ...

    def list_recent(self, limit: int = 20) -> list[FeedbackRecord]: ...


class RagContextRepo(Protocol):
    def save(self, context: RagContext) -> RagContext: ...

    def list_active(self, kinds: Iterable[str] | None = None, limit: int = 50) -> list[RagContext]: ...


class PipelineLogRepo(Protocol):
    def create_run(self) -> int: ...

    def finish_run(self, run_id: int, status: str, error: str | None = None) -> None: ...

    def log_stage(
        self,
        run_id: int,
        stage: str,
        status: str,
        article_id: int | None = None,
        latency_ms: int = 0,
        tokens_in: int = 0,
        tokens_out: int = 0,
        est_cost_usd: float = 0,
        message: str | None = None,
    ) -> None: ...

    def list_logs(self, run_id: int | None = None, limit: int = 100) -> list[PipelineLogRecord]: ...

    def list_runs(self, limit: int = 50) -> list[PipelineRunRecord]: ...
