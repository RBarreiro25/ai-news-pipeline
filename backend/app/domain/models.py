from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


class ArticleStatus(StrEnum):
    FETCHED = "FETCHED"
    FILTERED_OUT = "FILTERED_OUT"
    DUPLICATE = "DUPLICATE"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"


class InsightStatus(StrEnum):
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EDITED = "EDITED"
    PUBLISHED = "PUBLISHED"


class RiskFlag(StrEnum):
    LOW_CONFIDENCE = "low_confidence"
    LOW_RELEVANCE = "low_relevance"
    PROMPT_INJECTION_SUSPECTED = "prompt_injection_suspected"
    UNKNOWN_SOURCE = "unknown_source"
    SENSITIVE_TOPIC = "sensitive_topic"
    DUPLICATE_RISK = "duplicate_risk"


@dataclass(slots=True)
class TokenUsage:
    tokens_in: int = 0
    tokens_out: int = 0
    estimated_cost_usd: float = 0.0

    def add(self, other: "TokenUsage") -> None:
        self.tokens_in += other.tokens_in
        self.tokens_out += other.tokens_out
        self.estimated_cost_usd += other.estimated_cost_usd


@dataclass(slots=True)
class Article:
    source: str
    url: str
    title: str
    normalized_title: str
    content: str
    content_hash: str
    id: int | None = None
    lang: str = "en"
    published_at: datetime | None = None
    fetched_at: datetime | None = None
    embedding: list[float] | None = None
    status: ArticleStatus = ArticleStatus.FETCHED


@dataclass(slots=True)
class RagContext:
    kind: str
    text: str
    id: int | None = None
    embedding: list[float] | None = None
    active: bool = True


@dataclass(slots=True)
class AIAnalysis:
    relevance_score: float
    summary: str
    business_impact: str
    confidence_score: float
    reasoning: str = ""
    token_usage: TokenUsage = field(default_factory=TokenUsage)


@dataclass(slots=True)
class GovernanceResult:
    confidence_score: float
    risk_flags: list[RiskFlag] = field(default_factory=list)
    requires_review: bool = True
    notes: str = ""


@dataclass(slots=True)
class ProcessedInsight:
    article_id: int
    summary: str
    business_impact: str
    relevance_score: float
    confidence_score: float
    risk_flags: list[RiskFlag]
    id: int | None = None
    run_id: int | None = None
    status: InsightStatus = InsightStatus.PENDING_REVIEW
    edited_summary: str | None = None
    reviewer: str | None = None
    decided_at: datetime | None = None
    teams_message_payload: dict[str, object] | None = None


@dataclass(slots=True)
class DeliveryResult:
    ok: bool
    provider: str
    payload: dict[str, object]
    message: str = ""


@dataclass(slots=True)
class PipelineRunSummary:
    run_id: int
    fetched: int
    processed: int
    stopped: int
    failed: int


@dataclass(slots=True)
class PipelineRunRecord:
    id: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    error: str | None = None


@dataclass(slots=True)
class PipelineLogRecord:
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


@dataclass(slots=True)
class FeedbackRecord:
    action: str
    reviewer: str | None = None
    notes: str | None = None
    delta_signals: dict[str, object] = field(default_factory=dict)
    id: int | None = None
    insight_id: int | None = None
    created_at: datetime | None = None
