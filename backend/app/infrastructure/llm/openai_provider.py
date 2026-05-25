from collections.abc import Sequence

from openai import OpenAI
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from app.application.prompts.analysis import SYSTEM_PROMPT, build_user_prompt
from app.config import Settings
from app.domain.models import AIAnalysis, Article, FeedbackRecord, RagContext, TokenUsage


MODEL_PRICING_PER_1M = {
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1": (2.00, 8.00),
    "gpt-4o-mini": (0.15, 0.60),
}


class ArticleAnalysisPayload(BaseModel):
    relevance_score: float = Field(ge=0, le=1)
    summary: str = Field(min_length=1)
    business_impact: str = Field(min_length=1)
    confidence_score: float = Field(ge=0, le=1)
    reasoning: str = ""


class OpenAILLMProvider:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OpenAI(api_key=settings.openai_api_key)

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3))
    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        response = self.client.embeddings.create(model=self.settings.openai_embedding_model, input=list(texts))
        return [item.embedding for item in response.data]

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3))
    def analyze_article(
        self,
        article: Article,
        rag_context: Sequence[RagContext],
        feedback: Sequence[FeedbackRecord],
    ) -> AIAnalysis:
        response = self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(article, rag_context, feedback)},
            ],
            response_format={"type": "json_object"},
        )
        payload = ArticleAnalysisPayload.model_validate_json(response.choices[0].message.content or "{}")
        usage = response.usage
        token_usage = TokenUsage(
            tokens_in=usage.prompt_tokens if usage else 0,
            tokens_out=usage.completion_tokens if usage else 0,
            estimated_cost_usd=self._estimate_cost(
                usage.prompt_tokens if usage else 0,
                usage.completion_tokens if usage else 0,
            ),
        )
        return AIAnalysis(
            relevance_score=payload.relevance_score,
            summary=payload.summary,
            business_impact=payload.business_impact,
            confidence_score=payload.confidence_score,
            reasoning=payload.reasoning,
            token_usage=token_usage,
        )

    def _estimate_cost(self, tokens_in: int, tokens_out: int) -> float:
        input_rate, output_rate = MODEL_PRICING_PER_1M.get(self.settings.openai_model, MODEL_PRICING_PER_1M["gpt-4.1-mini"])
        return round(((tokens_in * input_rate) + (tokens_out * output_rate)) / 1_000_000, 6)
