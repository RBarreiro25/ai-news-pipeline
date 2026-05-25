from app.application.pipeline.context import PipelineContext
from app.domain.models import ArticleStatus, RiskFlag
from app.domain.ports import ArticleRepo, RagContextRepo


class PrefilterStage:
    name = "prefilter"

    def __init__(self, article_repo: ArticleRepo, rag_repo: RagContextRepo, min_content_length: int = 280) -> None:
        self.article_repo = article_repo
        self.rag_repo = rag_repo
        self.min_content_length = min_content_length

    def run(self, ctx: PipelineContext) -> PipelineContext:
        allowed_sources = {item.text.strip().lower() for item in self.rag_repo.list_active(["allowed_source"])}
        blocked_topics = [item.text.strip().lower() for item in self.rag_repo.list_active(["blocked"])]

        if ctx.article.lang and not ctx.article.lang.lower().startswith("en"):
            return self._stop(ctx, "non-English article")

        if len(ctx.article.content.strip()) < self.min_content_length:
            return self._stop(ctx, "content below minimum length")

        if allowed_sources and ctx.article.source.lower() not in allowed_sources:
            ctx.risk_flags.append(RiskFlag.UNKNOWN_SOURCE)

        article_text = f"{ctx.article.title}\n{ctx.article.content}".lower()
        if any(topic in article_text for topic in blocked_topics):
            return self._stop(ctx, "blocked topic")

        return ctx

    def _stop(self, ctx: PipelineContext, reason: str) -> PipelineContext:
        ctx.article.status = ArticleStatus.FILTERED_OUT
        if ctx.article.id:
            self.article_repo.update_status(ctx.article.id, ArticleStatus.FILTERED_OUT.value)
        ctx.should_stop = True
        ctx.stop_reason = reason
        return ctx
