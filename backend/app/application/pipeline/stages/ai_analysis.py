from app.application.pipeline.context import PipelineContext
from app.domain.ports import FeedbackRepo, LLMProvider


class AIAnalysisStage:
    name = "ai_analysis"

    def __init__(self, llm: LLMProvider, feedback_repo: FeedbackRepo) -> None:
        self.llm = llm
        self.feedback_repo = feedback_repo

    def run(self, ctx: PipelineContext) -> PipelineContext:
        ctx.analysis = self.llm.analyze_article(ctx.article, ctx.rag_context, self.feedback_repo.list_recent())
        ctx.token_usage.add(ctx.analysis.token_usage)
        return ctx
