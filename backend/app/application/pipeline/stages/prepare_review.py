from app.application.pipeline.context import PipelineContext
from app.domain.models import ArticleStatus, InsightStatus, ProcessedInsight
from app.domain.ports import ArticleRepo, InsightRepo


class PrepareReviewStage:
    name = "prepare_review"

    def __init__(self, article_repo: ArticleRepo, insight_repo: InsightRepo) -> None:
        self.article_repo = article_repo
        self.insight_repo = insight_repo

    def run(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.analysis is None or ctx.governance is None or ctx.article.id is None:
            raise ValueError("analysis, governance and persisted article are required before review")

        self.insight_repo.save(
            ProcessedInsight(
                article_id=ctx.article.id,
                run_id=ctx.run_id,
                summary=ctx.analysis.summary,
                business_impact=ctx.analysis.business_impact,
                relevance_score=ctx.analysis.relevance_score,
                confidence_score=ctx.governance.confidence_score,
                risk_flags=ctx.governance.risk_flags,
                status=InsightStatus.PENDING_REVIEW,
            )
        )
        self.article_repo.update_status(ctx.article.id, ArticleStatus.PROCESSED.value)
        return ctx
