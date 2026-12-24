# OpenQuant

End-to-end financial intelligence and quantitative analytics platform.

> **Status:** Phase 0 complete — architecture and system design.
> Implementation starts in Phase 1 (data acquisition).

## What it does

OpenQuant ingests market, news, social, fundamental and economic data;
transforms it through a lakehouse; derives NLP, ML and quantitative
intelligence; and exposes it via APIs, dashboards and an AI research
assistant.

## Architecture

See [`docs/architecture/system_architecture.md`](docs/architecture/system_architecture.md)
for the eight-layer architecture and Mermaid diagrams.

## Tech stack (by phase)

| Phase | Area | Key tech |
|---|---|---|
| 0 | Architecture | Mermaid, ADRs |
| 1 | Data acquisition | Python, HTTPX, Pydantic, Polars |
| 2 | Lakehouse | Postgres, Timescale, MinIO, Parquet, Delta, Redis |
| 4 | Analytics engineering | dbt, Superset |
| 5 | NLP | NLTK, spaCy, FinBERT, Transformers, OpenSearch |
| 6 | ML & DL | scikit-learn, XGBoost, LightGBM, PyTorch, SHAP |
| 9 | Backend | FastAPI, SQLAlchemy, Alembic, Redis |
| 10 | Frontend | React, TypeScript, Next.js, Tailwind |
| 7 | Quant research | vectorbt, Backtrader, PyPortfolioOpt |
| 8 | MLOps | MLflow, Feast |
| 3 | Distributed | Spark, Kafka, Airflow, Delta |
| 11 | Assistant | Ollama, sentence-transformers, pgvector |
| 12 | Infra | Docker, Traefik, Kubernetes (Kind), Terraform |
| 13 | Observability | Prometheus, Grafana, Loki, OpenTelemetry |
| 14 | Quality | pytest, Playwright, Vitest, GitHub Actions |
| 15 | Advanced research | HMM, TFT, ensembles |
| 16 | Docs & release | — |

## Repository layout
openquant/
├── docs/ # architecture, database, api, ADRs, ml, runbooks
├── src/openquant/ # modular monolith package
│ ├── ingestion/ # Phase 1
│ ├── storage/ # Phase 2
│ ├── analytics/ # Phase 4
│ ├── nlp/ # Phase 5
│ ├── ml/ # Phase 6
│ ├── backtest/ # Phase 7
│ ├── api/ # Phase 9
│ ├── assistant/ # Phase 11
│ └── shared/ # config, logging, protocols, errors
├── tests/ # unit, integration, data, ml
├── dags/ # Airflow (Phase 3)
├── spark_jobs/ # PySpark (Phase 3)
├── dbt/ # dbt project (Phase 4)
├── ingestion/ # standalone connector scripts (Phase 1)
├── nlp/ ml/ backtest/ # phase work areas
├── feature_store/ # Feast (Phase 8)
├── data/ # local bronze/silver/gold (gitignored)
├── config/ # non-secret config
├── scripts/ # ops scripts
├── .github/workflows/ # CI (Phase 14)
├── docs/runbooks/ # ops runbooks
├── pyproject.toml
├── Makefile
├── .env.example
└── README.md

text

## Getting started (Phase 0)

```bash
git clone <repo> && cd openquant
cp .env.example .env       # fill values when needed
make install
make lint
make typecheck
make test
Roadmap
See docs/project_plan.md for the 16-phase
execution plan and docs/phase_0_checklist.md
for Phase 0 completion criteria.

Scope boundary
OpenQuant is a research and simulation platform. Historical backtesting
and predictive models do not establish future profitability and are not
investment advice.
