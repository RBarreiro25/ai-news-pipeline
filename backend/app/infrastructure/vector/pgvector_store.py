from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import RagContext
from app.infrastructure.db.orm import ArticleORM, RagContextORM
from app.infrastructure.db.repositories import rag_from_orm


class PgVectorStore:
    def __init__(self, session: Session) -> None:
        self.session = session

    def search_rag_context(self, embedding: Sequence[float], limit: int = 5) -> list[RagContext]:
        rows = self.session.scalars(
            select(RagContextORM)
            .where(RagContextORM.active.is_(True), RagContextORM.embedding.is_not(None))
            .order_by(RagContextORM.embedding.cosine_distance(list(embedding)))
            .limit(limit)
        ).all()
        return [rag_from_orm(row) for row in rows]

    def has_similar_article(
        self,
        embedding: Sequence[float],
        threshold: float = 0.92,
        exclude_article_id: int | None = None,
    ) -> bool:
        distance_limit = 1 - threshold
        stmt = select(ArticleORM.id).where(ArticleORM.embedding.is_not(None))
        if exclude_article_id is not None:
            stmt = stmt.where(ArticleORM.id != exclude_article_id)
        row = self.session.scalar(stmt.order_by(ArticleORM.embedding.cosine_distance(list(embedding))).limit(1))
        if row is None:
            return False
        distance = self.session.scalar(
            select(ArticleORM.embedding.cosine_distance(list(embedding))).where(ArticleORM.id == row)
        )
        return bool(distance is not None and distance <= distance_limit)
