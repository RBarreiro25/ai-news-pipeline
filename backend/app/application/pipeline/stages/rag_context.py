from app.application.pipeline.context import PipelineContext
from app.domain.ports import RagContextRepo, VectorStore


class RagContextStage:
    name = "rag_context"

    def __init__(self, rag_repo: RagContextRepo, vector_store: VectorStore | None = None) -> None:
        self.rag_repo = rag_repo
        self.vector_store = vector_store

    def run(self, ctx: PipelineContext) -> PipelineContext:
        if self.vector_store and ctx.article.embedding:
            ctx.rag_context = self.vector_store.search_rag_context(ctx.article.embedding, limit=5)
        if not ctx.rag_context:
            ctx.rag_context = self.rag_repo.list_active(["priority", "competitor", "topic", "style"], limit=8)
        return ctx
