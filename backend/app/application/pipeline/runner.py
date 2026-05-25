import logging
from collections.abc import Sequence
from time import perf_counter

from app.application.pipeline.context import PipelineContext, PipelineStatus
from app.application.pipeline.stages.base import Stage
from app.domain.models import Article
from app.domain.ports import PipelineLogRepo

logger = logging.getLogger(__name__)


class PipelineRunner:
    def __init__(self, stages: Sequence[Stage], log_repo: PipelineLogRepo) -> None:
        self.stages = list(stages)
        self.log_repo = log_repo

    def run_article(self, article: Article, run_id: int | None = None) -> PipelineContext:
        owns_run = run_id is None
        active_run_id = run_id or self.log_repo.create_run()
        ctx = PipelineContext(run_id=active_run_id, article=article)
        current_stage = "runner"
        start = perf_counter()

        try:
            for stage in self.stages:
                current_stage = stage.name
                before_in = ctx.token_usage.tokens_in
                before_out = ctx.token_usage.tokens_out
                before_cost = ctx.token_usage.estimated_cost_usd
                start = perf_counter()

                ctx = stage.run(ctx)

                self.log_repo.log_stage(
                    run_id=ctx.run_id,
                    article_id=ctx.article.id,
                    stage=stage.name,
                    status="STOPPED" if ctx.should_stop else "SUCCESS",
                    latency_ms=int((perf_counter() - start) * 1000),
                    tokens_in=ctx.token_usage.tokens_in - before_in,
                    tokens_out=ctx.token_usage.tokens_out - before_out,
                    est_cost_usd=ctx.token_usage.estimated_cost_usd - before_cost,
                    message=ctx.stop_reason,
                )

                if ctx.should_stop:
                    if owns_run:
                        self.log_repo.finish_run(ctx.run_id, PipelineStatus.STOPPED.value, ctx.stop_reason)
                    return ctx

            if owns_run:
                self.log_repo.finish_run(ctx.run_id, PipelineStatus.COMPLETED.value)
            return ctx

        except Exception as exc:
            logger.exception("Pipeline failed at run %s", active_run_id)
            self.log_repo.log_stage(
                run_id=active_run_id,
                article_id=ctx.article.id,
                stage=current_stage,
                status=PipelineStatus.FAILED.value,
                latency_ms=int((perf_counter() - start) * 1000),
                message=str(exc),
            )
            if owns_run:
                self.log_repo.finish_run(active_run_id, PipelineStatus.FAILED.value, str(exc))
            raise
