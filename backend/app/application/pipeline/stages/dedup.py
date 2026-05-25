from app.application.pipeline.context import PipelineContext
from app.domain.models import ArticleStatus
from app.domain.ports import ArticleRepo, VectorStore


class DedupStage:
    name = "dedup"

    def __init__(self, article_repo: ArticleRepo, vector_store: VectorStore | None = None) -> None:
        self.article_repo = article_repo
        self.vector_store = vector_store

    def run(self, ctx: PipelineContext) -> PipelineContext:
        existing_url = self.article_repo.get_by_url(ctx.article.url)
        existing_title = self.article_repo.get_by_normalized_title(ctx.article.normalized_title)

        if self._is_existing_processed(existing_url, ctx.article.id) or self._is_existing_processed(
            existing_title, ctx.article.id
        ):
            return self._stop(ctx, "duplicate URL or title")

        if (
            self.vector_store
            and ctx.article.embedding
            and self.vector_store.has_similar_article(ctx.article.embedding, exclude_article_id=ctx.article.id)
        ):
            return self._stop(ctx, "semantic duplicate")

        return ctx

    def _is_existing_processed(self, existing: object | None, article_id: int | None) -> bool:
        if not existing:
            return False
        existing_id = getattr(existing, "id", None)
        existing_status = getattr(existing, "status", ArticleStatus.FETCHED)
        return existing_id != article_id or existing_status != ArticleStatus.FETCHED

    def _stop(self, ctx: PipelineContext, reason: str) -> PipelineContext:
        should_mark_duplicate = ctx.article.status == ArticleStatus.FETCHED
        ctx.article.status = ArticleStatus.DUPLICATE if should_mark_duplicate else ctx.article.status
        if ctx.article.id and should_mark_duplicate:
            self.article_repo.update_status(ctx.article.id, ArticleStatus.DUPLICATE.value)
        ctx.should_stop = True
        ctx.stop_reason = reason
        return ctx
