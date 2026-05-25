from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import articles, feedback, insights, pipeline, rag
from app.config import get_settings
from app.logging import configure_logging

settings = get_settings()
configure_logging(settings.openai_api_key, settings.teams_webhook_url, settings.database_url)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pipeline.router, prefix="/api")
app.include_router(articles.router, prefix="/api")
app.include_router(insights.router, prefix="/api")
app.include_router(rag.router, prefix="/api")
app.include_router(feedback.router, prefix="/api")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "environment": settings.environment}
