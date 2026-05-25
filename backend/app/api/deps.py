from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.pipeline.runner import PipelineRunner
from app.application.pipeline.stages import (
    AIAnalysisStage,
    DedupStage,
    GovernanceStage,
    PrefilterStage,
    PrepareReviewStage,
    RagContextStage,
)
from app.application.services import FeedbackService, PipelineService, PublishService, ReviewService
from app.config import Settings, get_settings
from app.domain.ports import LLMProvider, Publisher
from app.infrastructure.db.base import get_db_session
from app.infrastructure.db.repositories import (
    SqlArticleRepo,
    SqlFeedbackRepo,
    SqlInsightRepo,
    SqlPipelineLogRepo,
    SqlRagContextRepo,
)
from app.infrastructure.llm import MockLLMProvider, OpenAILLMProvider
from app.infrastructure.news import RssNewsSource
from app.infrastructure.publishers import TeamsMockPublisher, TeamsWebhookPublisher
from app.infrastructure.vector import PgVectorStore


def get_session() -> Generator[Session, None, None]:
    yield from get_db_session()


def get_settings_dep() -> Settings:
    return get_settings()


def get_publisher(settings: Settings = Depends(get_settings_dep)) -> Publisher:
    if settings.publisher_mode == "webhook":
        return TeamsWebhookPublisher(settings)
    return TeamsMockPublisher()


def get_llm_provider(settings: Settings) -> LLMProvider:
    if settings.llm_mode.lower() == "openai":
        return OpenAILLMProvider(settings)
    return MockLLMProvider()


def get_pipeline_service(
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings_dep),
) -> PipelineService:
    article_repo = SqlArticleRepo(session)
    insight_repo = SqlInsightRepo(session)
    feedback_repo = SqlFeedbackRepo(session)
    rag_repo = SqlRagContextRepo(session)
    log_repo = SqlPipelineLogRepo(session)
    llm = get_llm_provider(settings)
    vector_store = PgVectorStore(session)
    runner = PipelineRunner(
        stages=[
            PrefilterStage(article_repo, rag_repo),
            DedupStage(article_repo, vector_store),
            RagContextStage(rag_repo, vector_store),
            AIAnalysisStage(llm, feedback_repo),
            GovernanceStage(settings.confidence_threshold, settings.relevance_threshold),
            PrepareReviewStage(article_repo, insight_repo),
        ],
        log_repo=log_repo,
    )
    return PipelineService(RssNewsSource(settings), article_repo, llm, runner, log_repo)


def get_review_service(
    session: Session = Depends(get_session),
    publisher: Publisher = Depends(get_publisher),
) -> ReviewService:
    article_repo = SqlArticleRepo(session)
    insight_repo = SqlInsightRepo(session)
    feedback_service = FeedbackService(SqlFeedbackRepo(session))
    publish_service = PublishService(insight_repo, article_repo, publisher)
    return ReviewService(insight_repo, feedback_service, publish_service)
