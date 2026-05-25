from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_session
from app.api.schemas import ArticleResponse
from app.infrastructure.db.repositories import SqlArticleRepo

router = APIRouter(prefix="/articles", tags=["articles"])


@router.get("", response_model=list[ArticleResponse])
def list_articles(session: Session = Depends(get_session), limit: int = 50) -> list[ArticleResponse]:
    articles = SqlArticleRepo(session).list_recent(limit)
    return [ArticleResponse.from_domain(article) for article in articles]
