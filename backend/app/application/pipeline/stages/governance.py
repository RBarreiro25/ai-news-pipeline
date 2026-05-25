from app.application.pipeline.context import PipelineContext
from app.domain.models import GovernanceResult, RiskFlag
from app.domain.security import has_prompt_injection_risk


class GovernanceStage:
    name = "governance"

    def __init__(self, confidence_threshold: float, relevance_threshold: float) -> None:
        self.confidence_threshold = confidence_threshold
        self.relevance_threshold = relevance_threshold

    def run(self, ctx: PipelineContext) -> PipelineContext:
        flags = list(dict.fromkeys(ctx.risk_flags))

        if has_prompt_injection_risk(ctx.article.content):
            flags.append(RiskFlag.PROMPT_INJECTION_SUSPECTED)

        if ctx.analysis:
            if ctx.analysis.confidence_score < self.confidence_threshold:
                flags.append(RiskFlag.LOW_CONFIDENCE)
            if ctx.analysis.relevance_score < self.relevance_threshold:
                flags.append(RiskFlag.LOW_RELEVANCE)

        flags = list(dict.fromkeys(flags))
        ctx.governance = GovernanceResult(
            confidence_score=ctx.analysis.confidence_score if ctx.analysis else 0,
            risk_flags=flags,
            requires_review=True,
        )
        ctx.risk_flags = flags
        return ctx
