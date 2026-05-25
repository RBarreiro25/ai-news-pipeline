from typing import Protocol

from app.application.pipeline.context import PipelineContext


class Stage(Protocol):
    name: str

    def run(self, ctx: PipelineContext) -> PipelineContext: ...
