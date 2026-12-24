# OpenQuant — Project Plan (Phase 0)

## Objectives

1. Build an end-to-end financial intelligence platform combining market,
   news, social, fundamental and economic data.
2. Demonstrate data engineering (lakehouse, dbt, Spark, Kafka, Airflow).
3. Demonstrate NLP + ML with temporally-correct evaluation.
4. Demonstrate quantitative research (backtesting, portfolio, risk).
5. Demonstrate full-stack engineering (FastAPI, Next.js, Docker, K8s).
6. Demonstrate an AI research assistant with citations and guardrails.

## Target users and use cases

| User | Use case |
|---|---|
| Quantitative researcher | Explore signals, backtest strategies, inspect model predictions |
| Data engineer | Monitor pipelines, data quality, lineage |
| Analyst | Read news/sentiment intelligence, compare companies |
| Portfolio manager | Portfolio construction, risk analytics |
| Platform admin | Users, roles, system health |
| Learner/portfolio reviewer | Inspect architecture, code, docs, demos |

## Functional requirements (summary)

- FR1 Ingest market, news, social, fundamental, economic data reliably.
- FR2 Store in Bronze/Silver/Gold with quality checks and versioning.
- FR3 Compute financial KPIs and dimensional models (dbt).
- FR4 NLP: sentiment, entities, events, embeddings, search.
- FR5 ML: features, models, temporal validation, explainability.
- FR6 Quant: backtesting with costs, portfolio optimization, risk.
- FR7 MLOps: tracking, registry, eval gates, drift, retraining.
- FR8 APIs: documented, authenticated, versioned.
- FR9 Frontend: 13 pages, charts, auth.
- FR10 Assistant: RAG + tool calling with citations.
- FR11 Infra: Docker, K8s, Terraform, observability, CI/CD.

## Non-functional requirements

- Reproducible local run (`docker compose up` or documented steps).
- Test coverage: unit + integration + data + ML + E2E.
- Security: OWASP Top 10, secret management, RBAC.
- Observability: metrics, logs, traces.
- Performance: API p95 < 300ms cached < 50ms; inference p95 < 150ms.

## Reusable components from prior projects

| From | Reuse |
|---|---|
| OpenBI | dbt patterns, Superset dashboards, Airflow DAG conventions, lakehouse layout, infra patterns |
| Stock Sentiment | Ingestion connectors, FinBERT sentiment pipeline, MLP experiment (to be leakage-audited), backtesting ideas |

## Coding standards

- Python 3.11+, `ruff` (lint + format), `mypy` (strict on `src/`).
- Type hints everywhere in `src/`; Pydantic for boundaries.
- `structlog` for structured logs; correlation IDs on requests.
- Tests: `pytest`, coverage gate 80% on `src/`.
- Commits: Conventional Commits (`feat:`, `fix:`, `docs:`...).
- Branches: `main` protected; feature branches `feat/<scope>`.
- Docs: every module has a `README.md`; decisions in ADRs.

## Phase execution order (reordered, 16 phases / 15 slots)

| Slot | Phase | Name |
|---|---|---|
| 1 | 0 | Architecture & System Design |
| 2 | 1 | Data Acquisition |
| 3 | 2 | Data Lakehouse |
| 4 | 4 | Analytics Engineering |
| 5 | 5 | Financial NLP |
| 6 | 6 | ML & Deep Learning |
| 7 | 9 | Backend Engineering |
| 8 | 10 | Frontend Engineering |
| 9 | 7 | Quantitative Research |
| 10 | 8 | Feature Store & MLOps |
| 11 | 3 | Distributed Processing |
| 12 | 11 | AI Research Assistant |
| 13 | 12 | Infrastructure & DevOps |
| 14 | 13 + 14 | Monitoring + Testing/Security (parallel) |
| 15 | 15 | Advanced Research |
| 16 | 16 | Documentation & Release |
