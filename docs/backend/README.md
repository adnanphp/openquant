# Backend (Phase 9)

## Stack
- FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic
- JWT auth (python-jose, bcrypt via passlib)
- Redis caching (cache_get/cache_set)
- Prometheus metrics (prometheus-fastapi-instrumentator)
- OpenTelemetry tracing (OTLP collector)

## Endpoints
- `/api/v1/auth/{register,login,refresh}` — JWT + RBAC
- `/api/v1/stocks`, `/api/v1/stocks/{symbol}/prices` — from `analytics_marts`
- `/api/v1/sentiment/{symbol}` — FinBERT from `public.sentiment_scores`
- `/api/v1/backtesting/run` — vectorbt MA crossover
- `/api/v1/models` — MLflow registry inspection
- `/api/v1/analytics/market-overview` — top movers
- `/api/v1/assistant/query` — RAG + tool calling (auth required)
- `/api/v1/contracts` — data contract validation (Phase 15)
- `/health`, `/ready`, `/metrics`

## OpenAPI
- `http://localhost:8000/docs`
