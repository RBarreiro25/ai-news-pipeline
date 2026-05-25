from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models import (
    Article,
    FeedbackRecord,
    PipelineLogRecord,
    PipelineRunRecord,
    PipelineRunSummary,
    ProcessedInsight,
    RagContext,
)


class ArticleResponse(BaseModel):
    id: int | None
    source: str
    url: str
    title: str
    content: str
    lang: str
    published_at: datetime | None
    fetched_at: datetime | None
    status: str

    @classmethod
    def from_domain(cls, article: Article) -> "ArticleResponse":
        return cls(
            id=article.id,
            source=article.source,
            url=article.url,
            title=article.title,
            content=article.content,
            lang=article.lang,
            published_at=article.published_at,
            fetched_at=article.fetched_at,
            status=article.status.value,
        )


class InsightResponse(BaseModel):
    id: int | None
    article_id: int
    run_id: int | None
    summary: str
    business_impact: str
    relevance_score: float
    confidence_score: float
    risk_flags: list[str]
    status: str
    edited_summary: str | None
    reviewer: str | None
    decided_at: datetime | None
    teams_message_payload: dict[str, object] | None

    @classmethod
    def from_domain(cls, insight: ProcessedInsight) -> "InsightResponse":
        return cls(
            id=insight.id,
            article_id=insight.article_id,
            run_id=insight.run_id,
            summary=insight.summary,
            business_impact=insight.business_impact,
            relevance_score=insight.relevance_score,
            confidence_score=insight.confidence_score,
            risk_flags=[flag.value for flag in insight.risk_flags],
            status=insight.status.value,
            edited_summary=insight.edited_summary,
            reviewer=insight.reviewer,
            decided_at=insight.decided_at,
            teams_message_payload=insight.teams_message_payload,
        )


class InsightDetailResponse(BaseModel):
    insight: InsightResponse
    article: ArticleResponse | None = None


class ReviewDecisionRequest(BaseModel):
    reviewer: str | None = None
    notes: str | None = None
    publish: bool = True


class ManualArticleRequest(BaseModel):
    source: str = Field(min_length=1)
    url: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    lang: str = "en"


class InsightEditRequest(BaseModel):
    edited_summary: str = Field(min_length=1)
    reviewer: str | None = None


class RagContextCreate(BaseModel):
    kind: str = Field(min_length=1)
    text: str = Field(min_length=1)
    active: bool = True


class RagContextResponse(BaseModel):
    id: int | None
    kind: str
    text: str
    active: bool

    @classmethod
    def from_domain(cls, context: RagContext) -> "RagContextResponse":
        return cls(id=context.id, kind=context.kind, text=context.text, active=context.active)


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None
    insight_id: int | None
    action: str
    reviewer: str | None
    notes: str | None
    delta_signals: dict[str, object]
    created_at: datetime | None

    @classmethod
    def from_domain(cls, feedback: FeedbackRecord) -> "FeedbackResponse":
        return cls(
            id=feedback.id,
            insight_id=feedback.insight_id,
            action=feedback.action,
            reviewer=feedback.reviewer,
            notes=feedback.notes,
            delta_signals=feedback.delta_signals,
            created_at=feedback.created_at,
        )


class PipelineRunResponse(BaseModel):
    run_id: int
    fetched: int
    processed: int
    stopped: int
    failed: int

    @classmethod
    def from_domain(cls, summary: PipelineRunSummary) -> "PipelineRunResponse":
        return cls(
            run_id=summary.run_id,
            fetched=summary.fetched,
            processed=summary.processed,
            stopped=summary.stopped,
            failed=summary.failed,
        )


class PipelineRunRecordResponse(BaseModel):
    id: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    error: str | None

    @classmethod
    def from_domain(cls, run: PipelineRunRecord) -> "PipelineRunRecordResponse":
        return cls(
            id=run.id,
            started_at=run.started_at,
            finished_at=run.finished_at,
            status=run.status,
            error=run.error,
        )


class PipelineLogResponse(BaseModel):
    id: int
    run_id: int
    article_id: int | None
    stage: str
    status: str
    latency_ms: int
    tokens_in: int
    tokens_out: int
    est_cost_usd: float
    message: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, log: PipelineLogRecord) -> "PipelineLogResponse":
        return cls(
            id=log.id,
            run_id=log.run_id,
            article_id=log.article_id,
            stage=log.stage,
            status=log.status,
            latency_ms=log.latency_ms,
            tokens_in=log.tokens_in,
            tokens_out=log.tokens_out,
            est_cost_usd=log.est_cost_usd,
            message=log.message,
            created_at=log.created_at,
        )
