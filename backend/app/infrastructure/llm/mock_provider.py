import hashlib
import math
from collections.abc import Sequence

from app.domain.models import AIAnalysis, Article, FeedbackRecord, RagContext, TokenUsage
from app.domain.security import has_prompt_injection_risk


class MockLLMProvider:
    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._embedding(text) for text in texts]

    def analyze_article(
        self,
        article: Article,
        rag_context: Sequence[RagContext],
        feedback: Sequence[FeedbackRecord],
    ) -> AIAnalysis:
        text = f"{article.title} {article.content}".lower()
        context_text = " ".join(item.text.lower() for item in rag_context)
        matches = sum(1 for word in ["ai", "security", "microsoft", "enterprise", "cloud", "data"] if word in text)
        context_bonus = 0.15 if any(word in text for word in context_text.split()) else 0
        relevance = min(0.95, 0.45 + matches * 0.08 + context_bonus)
        confidence = 0.55 if has_prompt_injection_risk(article.content) else min(0.92, 0.68 + matches * 0.04)
        summary = f"{article.title} has potential relevance for enterprise technology planning."
        impact = "Review for implications across technology strategy, security posture, and vendor roadmap decisions."
        return AIAnalysis(
            relevance_score=round(relevance, 2),
            summary=summary,
            business_impact=impact,
            confidence_score=round(confidence, 2),
            reasoning="Deterministic mock analysis for local validation.",
            token_usage=TokenUsage(tokens_in=len(article.content.split()), tokens_out=80, estimated_cost_usd=0),
        )

    def _embedding(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values = [((digest[index % len(digest)] / 255) * 2) - 1 for index in range(1536)]
        norm = math.sqrt(sum(value * value for value in values)) or 1
        return [value / norm for value in values]
