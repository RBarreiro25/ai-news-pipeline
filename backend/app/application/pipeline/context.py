from dataclasses import dataclass, field
from enum import StrEnum

from app.domain.models import AIAnalysis, Article, GovernanceResult, RagContext, RiskFlag, TokenUsage


class PipelineStatus(StrEnum):
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    STOPPED = "STOPPED"
    FAILED = "FAILED"


@dataclass(slots=True)
class PipelineContext:
    run_id: int
    article: Article
    rag_context: list[RagContext] = field(default_factory=list)
    analysis: AIAnalysis | None = None
    governance: GovernanceResult | None = None
    token_usage: TokenUsage = field(default_factory=TokenUsage)
    risk_flags: list[RiskFlag] = field(default_factory=list)
    should_stop: bool = False
    stop_reason: str | None = None
