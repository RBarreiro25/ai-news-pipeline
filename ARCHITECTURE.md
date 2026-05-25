# Architecture

## Flow

```txt
RSS Sources
  -> Ingestion
  -> Pre-AI Filter
  -> Deduplication
  -> RAG Context
  -> Structured AI Analysis
  -> Governance
  -> Human Review
  -> Teams Publisher
  -> Feedback Memory
```

## Layers

- `domain`: pure dataclasses and ports.
- `application`: pipeline stages, runner, and use-case services.
- `infrastructure`: SQLAlchemy, OpenAI, pgvector, RSS, Teams adapters.
- `api`: FastAPI routers and request/response schemas.

Routers stay thin. Business logic belongs in application services. External systems sit behind ports.

## Deployment

- Backend: Render web service.
- Frontend: Netlify static site.
- Database: Supabase Postgres with pgvector.

## Key Decisions

- Deterministic stage chain instead of autonomous agents.
- Human approval before publication.
- Pre-filter and dedup before LLM calls.
- Structured model output validated at the boundary.
- Feedback memory through stored reviewer signals, not fine-tuning.
