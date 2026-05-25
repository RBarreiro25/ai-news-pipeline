from datetime import UTC, datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import (
    Article,
    ArticleStatus,
    FeedbackRecord,
    InsightStatus,
    PipelineLogRecord,
    PipelineRunRecord,
    ProcessedInsight,
    RagContext,
    RiskFlag,
)
from app.infrastructure.db.orm import (
    ArticleORM,
    FeedbackORM,
    InsightORM,
    PipelineLogORM,
    PipelineRunORM,
    RagContextORM,
    SeenUrlCacheORM,
)


def article_from_orm(row: ArticleORM) -> Article:
    return Article(
        id=row.id,
        source=row.source,
        url=row.url,
        title=row.title,
        normalized_title=row.normalized_title,
        content=row.content,
        content_hash=row.content_hash,
        lang=row.lang,
        published_at=row.published_at,
        fetched_at=row.fetched_at,
        embedding=row.embedding,
        status=ArticleStatus(row.status),
    )


def insight_from_orm(row: InsightORM) -> ProcessedInsight:
    return ProcessedInsight(
        id=row.id,
        article_id=row.article_id,
        run_id=row.run_id,
        summary=row.summary,
        business_impact=row.business_impact,
        relevance_score=row.relevance_score,
        confidence_score=row.confidence_score,
        risk_flags=[RiskFlag(flag) for flag in row.risk_flags],
        status=InsightStatus(row.status),
        edited_summary=row.edited_summary,
        reviewer=row.reviewer,
        decided_at=row.decided_at,
        teams_message_payload=row.teams_message_payload,
    )


def rag_from_orm(row: RagContextORM) -> RagContext:
    return RagContext(id=row.id, kind=row.kind, text=row.text, embedding=row.embedding, active=row.active)


def feedback_from_orm(row: FeedbackORM) -> FeedbackRecord:
    return FeedbackRecord(
        id=row.id,
        insight_id=row.insight_id,
        action=row.action,
        reviewer=row.reviewer,
        notes=row.notes,
        delta_signals=row.delta_signals,
        created_at=row.created_at,
    )


class SqlArticleRepo:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, article: Article) -> Article:
        row = ArticleORM(
            source=article.source,
            url=article.url,
            title=article.title,
            normalized_title=article.normalized_title,
            content=article.content,
            lang=article.lang,
            published_at=article.published_at,
            content_hash=article.content_hash,
            embedding=article.embedding,
            status=article.status.value,
        )
        self.session.add(row)
        self.session.flush()
        self.session.merge(SeenUrlCacheORM(url=article.url, content_hash=article.content_hash))
        self.session.commit()
        return article_from_orm(row)

    def get(self, article_id: int) -> Article | None:
        row = self.session.get(ArticleORM, article_id)
        return article_from_orm(row) if row else None

    def get_by_url(self, url: str) -> Article | None:
        row = self.session.scalar(select(ArticleORM).where(ArticleORM.url == url))
        return article_from_orm(row) if row else None

    def get_by_normalized_title(self, normalized_title: str) -> Article | None:
        row = self.session.scalar(select(ArticleORM).where(ArticleORM.normalized_title == normalized_title))
        return article_from_orm(row) if row else None

    def list_recent(self, limit: int = 50) -> list[Article]:
        rows = self.session.scalars(select(ArticleORM).order_by(ArticleORM.fetched_at.desc()).limit(limit)).all()
        return [article_from_orm(row) for row in rows]

    def update_status(self, article_id: int, status: str) -> None:
        row = self.session.get(ArticleORM, article_id)
        if row:
            row.status = status
            self.session.commit()


class SqlInsightRepo:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, insight: ProcessedInsight) -> ProcessedInsight:
        row = InsightORM(
            article_id=insight.article_id,
            run_id=insight.run_id,
            summary=insight.summary,
            business_impact=insight.business_impact,
            relevance_score=insight.relevance_score,
            confidence_score=insight.confidence_score,
            risk_flags=[flag.value for flag in insight.risk_flags],
            status=insight.status.value,
            edited_summary=insight.edited_summary,
            reviewer=insight.reviewer,
            decided_at=insight.decided_at,
            teams_message_payload=insight.teams_message_payload,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return insight_from_orm(row)

    def get(self, insight_id: int) -> ProcessedInsight | None:
        row = self.session.get(InsightORM, insight_id)
        return insight_from_orm(row) if row else None

    def list_pending(self, limit: int = 50) -> list[ProcessedInsight]:
        rows = self.session.scalars(
            select(InsightORM).where(InsightORM.status == InsightStatus.PENDING_REVIEW.value).limit(limit)
        ).all()
        return [insight_from_orm(row) for row in rows]

    def update(self, insight: ProcessedInsight) -> ProcessedInsight:
        row = self.session.get(InsightORM, insight.id)
        if row is None:
            raise ValueError(f"Insight {insight.id} not found")
        row.summary = insight.summary
        row.business_impact = insight.business_impact
        row.relevance_score = insight.relevance_score
        row.confidence_score = insight.confidence_score
        row.risk_flags = [flag.value for flag in insight.risk_flags]
        row.status = insight.status.value
        row.edited_summary = insight.edited_summary
        row.reviewer = insight.reviewer
        row.decided_at = insight.decided_at
        row.teams_message_payload = insight.teams_message_payload
        self.session.commit()
        self.session.refresh(row)
        return insight_from_orm(row)


class SqlFeedbackRepo:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, feedback: FeedbackRecord) -> FeedbackRecord:
        row = FeedbackORM(
            insight_id=feedback.insight_id,
            action=feedback.action,
            reviewer=feedback.reviewer,
            notes=feedback.notes,
            delta_signals=feedback.delta_signals,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return feedback_from_orm(row)

    def list_recent(self, limit: int = 20) -> list[FeedbackRecord]:
        rows = self.session.scalars(select(FeedbackORM).order_by(FeedbackORM.created_at.desc()).limit(limit)).all()
        return [feedback_from_orm(row) for row in rows]


class SqlRagContextRepo:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, context: RagContext) -> RagContext:
        row = RagContextORM(kind=context.kind, text=context.text, embedding=context.embedding, active=context.active)
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return rag_from_orm(row)

    def list_active(self, kinds: list[str] | None = None, limit: int = 50) -> list[RagContext]:
        stmt = select(RagContextORM).where(RagContextORM.active.is_(True))
        if kinds:
            stmt = stmt.where(RagContextORM.kind.in_(kinds))
        rows = self.session.scalars(stmt.limit(limit)).all()
        return [rag_from_orm(row) for row in rows]


class SqlPipelineLogRepo:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_run(self) -> int:
        row = PipelineRunORM(status="RUNNING")
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row.id

    def finish_run(self, run_id: int, status: str, error: str | None = None) -> None:
        row = self.session.get(PipelineRunORM, run_id)
        if row:
            row.status = status
            row.error = error
            row.finished_at = datetime.now(UTC)
            self.session.commit()

    def log_stage(
        self,
        run_id: int,
        stage: str,
        status: str,
        article_id: int | None = None,
        latency_ms: int = 0,
        tokens_in: int = 0,
        tokens_out: int = 0,
        est_cost_usd: float = 0,
        message: str | None = None,
    ) -> None:
        self.session.add(
            PipelineLogORM(
                run_id=run_id,
                article_id=article_id,
                stage=stage,
                status=status,
                latency_ms=latency_ms,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                est_cost_usd=est_cost_usd,
                message=message,
            )
        )
        self.session.commit()

    def list_logs(self, run_id: int | None = None, limit: int = 100) -> list[PipelineLogRecord]:
        stmt = select(PipelineLogORM).order_by(PipelineLogORM.created_at.desc()).limit(limit)
        if run_id is not None:
            stmt = stmt.where(PipelineLogORM.run_id == run_id)
        rows = self.session.scalars(stmt).all()
        return [
            PipelineLogRecord(
                id=row.id,
                run_id=row.run_id,
                article_id=row.article_id,
                stage=row.stage,
                status=row.status,
                latency_ms=row.latency_ms,
                tokens_in=row.tokens_in,
                tokens_out=row.tokens_out,
                est_cost_usd=row.est_cost_usd,
                message=row.message,
                created_at=row.created_at,
            )
            for row in rows
        ]

    def list_runs(self, limit: int = 50) -> list[PipelineRunRecord]:
        rows = self.session.scalars(select(PipelineRunORM).order_by(PipelineRunORM.started_at.desc()).limit(limit)).all()
        return [
            PipelineRunRecord(
                id=row.id,
                started_at=row.started_at,
                finished_at=row.finished_at,
                status=row.status,
                error=row.error,
            )
            for row in rows
        ]
