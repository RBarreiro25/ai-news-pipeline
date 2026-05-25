from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import feedparser

from app.config import Settings
from app.domain.article_utils import hash_content, normalize_title
from app.domain.models import Article
from app.domain.security import sanitize_text


class RssNewsSource:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def fetch(self) -> list[Article]:
        articles: list[Article] = []
        for feed_url in self.settings.rss_feeds:
            parsed = feedparser.parse(feed_url)
            source = parsed.feed.get("title") or feed_url
            for entry in parsed.entries:
                title = sanitize_text(entry.get("title", ""), 500)
                url = entry.get("link", "")
                content = self._entry_content(entry)
                if not title or not url or not content:
                    continue
                articles.append(
                    Article(
                        source=source,
                        url=url,
                        title=title,
                        normalized_title=normalize_title(title),
                        content=content,
                        lang=entry.get("language", "en"),
                        published_at=self._published_at(entry),
                        fetched_at=datetime.now(UTC),
                        content_hash=hash_content(content),
                    )
                )
        return articles

    def _entry_content(self, entry: dict) -> str:
        if entry.get("content"):
            return sanitize_text(entry["content"][0].get("value", ""), self.settings.max_article_chars)
        return sanitize_text(entry.get("summary", ""), self.settings.max_article_chars)

    def _published_at(self, entry: dict) -> datetime | None:
        value = entry.get("published") or entry.get("updated")
        if not value:
            return None
        try:
            dt = parsedate_to_datetime(value)
            return dt if dt.tzinfo else dt.replace(tzinfo=UTC)
        except (TypeError, ValueError):
            return None
