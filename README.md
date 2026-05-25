# Enterprise AI News Pipeline

Production-minded AI news pipeline for an AdaQuest AI Architect demo.

The system ingests RSS news, filters and deduplicates before LLM usage, enriches analysis with company context, routes generated insights through human review, and publishes approved items through a mocked Teams publisher. The architecture is deterministic, observable, and built around ports so OpenAI, Supabase pgvector, RSS, and Teams can be swapped later.

## Stack

- Backend: Python 3.11, FastAPI, SQLAlchemy 2, Alembic, OpenAI
- Frontend: Vite, React, TypeScript, Tailwind, React Query
- Database: Supabase Postgres with pgvector
- Deployment: Render backend, Netlify frontend

## Local Setup

```bash
cp .env.example .env
cd backend
pip install -e .
alembic upgrade head
uvicorn app.main:app --reload
```

```bash
cd frontend
npm install
npm run dev
```

## Deployment

Render runs the backend from `backend/` with:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Netlify builds the frontend from `frontend/` with:

```bash
npm run build
```

Set `DATABASE_URL` to the Supabase pooled or direct Postgres URL with `sslmode=require`. Enable the `vector` extension in Supabase or run the Alembic migration.

Use `LLM_MODE=mock` for local demo runs without OpenAI calls. Use `LLM_MODE=openai` on Render once `OPENAI_API_KEY` is configured.

Useful demo endpoints:

- `POST /api/pipeline/run` runs configured RSS feeds.
- `POST /api/pipeline/run/manual` runs one supplied article payload.
- `POST /api/pipeline/run/prompt-injection-demo` creates a malicious fixture that should land in review with `prompt_injection_suspected`.
- `POST /api/insights/{id}/approve` stores the mocked Teams payload.
- `POST /api/insights/{id}/reprocess` reruns the article behind an insight.
