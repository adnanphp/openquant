
# OpenQuant
### End-to-End Financial Intelligence & Quantitative Analytics Platform

<p align="center">
  <strong>From raw financial data to evidence-based quantitative research.</strong>
</p>

<p align="center">
  <a href="https://github.com/adnanphp/openquant/actions/workflows/ci.yml">
    <img src="https://github.com/adnanphp/openquant/actions/workflows/ci.yml/badge.svg" alt="OpenQuant CI">
  </a>
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python" alt="Python 3.12">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Next.js-15-black?logo=next.js" alt="Next.js">
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker" alt="Docker">
  <img src="https://img.shields.io/badge/Architecture-Modular%20Monolith-purple" alt="Architecture">
  <img src="https://img.shields.io/badge/Status-Active%20Development-success" alt="Development Status">
</p>

---

## Overview

**OpenQuant** is an end-to-end financial intelligence and quantitative analytics platform integrating financial data engineering, distributed processing, financial NLP, machine learning, quantitative research, MLOps, full-stack application development, and AI-assisted financial research.

The platform connects the complete financial data lifecycle:

**Market Data → Lakehouse → Analytics → NLP → Machine Learning → Quantitative Research → MLOps → APIs → Web Application → AI Research Assistant**

It combines the strongest capabilities of two earlier projects:

- **OpenBI:** Data engineering, dimensional modeling, dbt, Superset, and Airflow.
- **Stock Sentiment:** Financial data ingestion, FinBERT sentiment analysis, and machine learning.

The objective is not simply to integrate numerous technologies. It is to build a connected system in which each component has a defined responsibility and contributes to an end-to-end financial research workflow.

> A portfolio-grade engineering project demonstrating data engineering, distributed systems, temporal machine learning, quantitative research, MLOps, backend and frontend development, infrastructure automation, and AI integration.

---

## Table of Contents

- [Platform Capabilities](#platform-capabilities)
- [Architecture](#architecture)
- [Architecture Documentation](#architecture-documentation)
- [Technology Stack](#technology-stack)
- [Research Results](#research-results)
- [MLOps and Model Governance](#mlops-and-model-governance)
- [AI Research Assistant](#ai-research-assistant)
- [Getting Started](#getting-started)
- [Repository Structure](#repository-structure)
- [Development Roadmap](#development-roadmap)
- [CI and Security](#ci-and-security)
- [Research Limitations](#research-limitations)

---

## Platform Capabilities

| Capability | Implementation |
|---|---|
| **Financial Data Acquisition** | Market prices through yfinance, financial news through Finnhub and RSS, company fundamentals, and economic indicators through FRED. |
| **Lakehouse Architecture** | Bronze, Silver, and Gold data layers using MinIO, Parquet, and Delta Lake, integrated with TimescaleDB and Redis. |
| **Distributed Processing** | Apache Spark batch processing, Kafka KRaft streaming, Spark Structured Streaming, and Airflow orchestration. |
| **Analytics Engineering** | dbt dimensional modeling, fact and dimension tables, analytical marts, and automated data quality tests. |
| **Financial NLP** | FinBERT sentiment analysis, spaCy named entity recognition, ticker mapping, sentence-transformer embeddings, and OpenSearch vector search. |
| **Machine Learning** | XGBoost, LightGBM, walk-forward validation, temporal leakage auditing, feature engineering, and SHAP explainability. |
| **Quantitative Research** | Historical backtesting, portfolio optimization, risk analytics, Value at Risk, Conditional VaR, and Monte Carlo simulation. |
| **MLOps** | MLflow model registry, promotion gates, Feast feature store, Evidently drift detection, and automated retraining workflows. |
| **Full-Stack Application** | FastAPI backend, JWT authentication, Redis caching, Next.js frontend, dashboards, stock analysis, and backtesting interfaces. |
| **AI Research Assistant** | Retrieval-Augmented Generation, financial data tools, Groq LLM integration, pgvector retrieval, citations, and read-only guardrails. |

---

## Architecture

OpenQuant is organized into nine interconnected architectural layers.

```mermaid
flowchart TD
    A["1. Data Acquisition<br/>yfinance · Finnhub · RSS · FRED"]
    B["2. Data Engineering<br/>Python · Polars · Spark · Kafka · Airflow"]
    C["3. Data Storage<br/>PostgreSQL · TimescaleDB · MinIO · Delta · Redis"]
    D["4. Analytics Engineering<br/>dbt · Dimensional Models · Superset"]
    E["5. AI & Machine Learning<br/>FinBERT · spaCy · XGBoost · LightGBM · PyTorch"]
    F["6. Quantitative Research<br/>Backtesting · Portfolio Optimization · Risk"]
    G["7. MLOps<br/>MLflow · Feast · Evidently · Retraining"]
    H["8. Full-Stack Application<br/>FastAPI · Next.js · React · TypeScript"]
    I["9. AI Research Assistant<br/>RAG · Groq · pgvector · Tool Calling"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
    C --> E
    C --> F
    G --> E
    H --> C
    I --> C
```

The architecture is designed as a modular monolith with supporting distributed infrastructure and independently orchestrated data-processing components.

### Architecture documentation

The architecture diagrams are maintained separately under [`docs/architecture/`](docs/architecture/).

| Architecture | Diagram | Phase |
|---|---|---|
| Request / Response Path | [Request–Response Architecture](docs/architecture/phase-0/request-response-path.png) | Phase 0 |
| News → Sentiment → Price Relationship | [Financial Sentiment Flow](docs/architecture/phase-0/news-sentiment-price.png) | Phase 0 |
| Economic / Fundamental Flow | [Economic and Fundamental Data Flow](docs/architecture/phase-0/economic-fundamental-flow.png) | Phase 0 |
| Deployment Topology | [Target Deployment Architecture](docs/architecture/phase-0/deployment-topology.png) | Phase 0 |
| Streaming Architecture | [Streaming Data Flow](docs/architecture/phase-3/streaming-path.png) | Phase 3 |
| Backtesting and Portfolio | [Quantitative Research Flow](docs/architecture/phase-5/backtest-portfolio-flow.png) | Quantitative Research |
| AI Research Assistant | [AI Assistant Architecture](docs/architecture/phase-11/ai-research-assistant-flow.png) | Phase 11 |

For the expanded architecture documentation, see [`docs/architecture/system_architecture.md`](docs/architecture/system_architecture.md).

*Note: Target architecture diagrams describe intended infrastructure and capabilities; they should not be interpreted as proof that every component is currently deployed.*

---

## Technology Stack

| Area | Technologies |
|---|---|
| **Data Ingestion** | Python, HTTPX, Pydantic, Polars, yfinance, Finnhub, FRED, RSS |
| **Lakehouse** | PostgreSQL 16, TimescaleDB, MinIO, Parquet, Delta Lake, Redis, OpenSearch |
| **Distributed Processing** | Apache Spark 3.5, Kafka KRaft, Spark Structured Streaming, Airflow 2.9 |
| **Analytics Engineering** | dbt, Superset, SQL |
| **Natural Language Processing** | FinBERT, spaCy, sentence-transformers, NLTK, OpenSearch kNN |
| **Machine Learning** | scikit-learn, XGBoost, LightGBM, PyTorch, SHAP |
| **MLOps** | MLflow, Feast, Evidently, Airflow |
| **Quantitative Research** | vectorbt, Backtrader, PyPortfolioOpt, SciPy, hmmlearn, pytorch-forecasting |
| **Backend** | FastAPI, Pydantic, SQLAlchemy, Alembic, JWT, Redis |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, TanStack Query, Lightweight Charts, Recharts |
| **AI Assistant** | Groq LLM, pgvector, sentence-transformers, RAG, tool calling |
| **Infrastructure** | Docker, Docker Compose, Traefik, Kind/Kubernetes, Terraform |
| **Observability** | Prometheus, Grafana, Loki, Promtail, OpenTelemetry |
| **CI/CD and Quality** | GitHub Actions, pytest, Ruff, mypy, Trivy, Gitleaks |

---

## Research Results

### 1. Machine Learning — Temporal Validation

Daily equity direction prediction is evaluated using walk-forward validation rather than relying exclusively on random train/test splits.

| Model | Walk-Forward Accuracy | Walk-Forward AUC |
|---|---:|---:|
| XGBoost | 0.511 ± 0.024 | 0.504 ± 0.016 |
| LightGBM | 0.512 ± 0.021 | 0.507 ± 0.012 |
| **Majority-Class Baseline** | **0.5205** | — |

**Key finding:** Neither model outperforms the majority-class baseline out-of-sample.

Walk-forward AUC values around 0.50 indicate that the models have limited predictive discrimination for this task.

The earlier project's 92% MLP accuracy did not survive the temporal leakage audit. This demonstrates why temporal validation and meaningful baselines are essential in financial machine learning.

### 2. Temporal Leakage Audit

The feature availability and chronological evaluation checks produced the following results:

| Validation Check | Result |
|---|---|
| Feature availability | 0 violations |
| Forward filling | 24 / 18,056 rows (0.13%) |
| Chronological split | Zero date overlap |
| Majority-class baseline | 0.5205 |
| Yesterday-direction baseline | 0.5004 |

The feature availability condition is:

`available_at ≤ prediction_time`

This ensures that a feature is not used before it would realistically have been available.

### 3. Walk-Forward Backtesting

The backtesting evaluation exposes differences between training and out-of-sample performance.

| Fold | Train Sharpe | Test Sharpe | Gap |
|---|---:|---:|---:|
| 0 | 0.69 | 2.05 | +1.36 |
| 1 | 2.38 | 0.05 | −2.33 |
| 2 | 1.04 | 0.92 | −0.11 |
| 3 | 1.55 | 0.31 | −1.24 |
| 4 | 1.11 | 0.57 | −0.54 |

**Mean training Sharpe:** 1.36  
**Mean testing Sharpe:** 0.76  
**Average gap:** −0.60

The best-performing parameters change across folds, indicating instability and potential overfitting.

The full-period Sharpe ratio of 0.88 therefore overstates the strategy's generalizable performance.

---

## MLOps and Model Governance

OpenQuant integrates an ML lifecycle with explicit model evaluation and promotion criteria.

The model promotion workflow evaluates:

- Walk-forward predictive performance.
- Accuracy relative to a baseline.
- Model evaluation metrics.
- Promotion eligibility.
- Model registry status.

Example promotion decision:

```text
promote_if_gate_passes: promoted=False

Reasons:
  walk_forward_auc = 0.5043 < 0.54
  test_accuracy    = 0.5059 <= majority = 0.5205

Model version: 1
Registry stage: Staging
Production model: None
```

**The promotion gate correctly prevents an underperforming model from entering Production.**

The objective of MLOps is not simply to train and register models. It is to establish a controlled lifecycle in which models must satisfy measurable evaluation criteria before promotion.

---

## AI Research Assistant

The AI research assistant combines financial data retrieval, semantic search, language-model integration, and tool calling.

**Core components:**

- Retrieval-Augmented Generation (RAG).
- Groq LLM integration.
- pgvector semantic retrieval.
- Sentence-transformer embeddings.
- Financial sentiment retrieval.
- Tool-based access to research data.
- Source citations and evidence labels.
- Read-only operational guardrails.

### Example interaction

**Question:**

"What is the recent sentiment surrounding NVIDIA?"

**Illustrative response:**

Recent FinBERT sentiment for NVIDIA (NVDA):

- Positive: 3 articles.
- Neutral: 6 articles.
- Negative: 1 article.
- Average polarity: approximately +0.19.

The retrieved historical news suggests a predominantly neutral sentiment distribution with a positive minority.

**Tool execution:**

```text
get_sentiment(NVDA, limit=10)
```

**Retrieval evidence:**

```text
Retrieved articles: 5
Vector similarity scores: 0.689 → 0.653

Guardrails:
  read_only = true
  investment_advice = false
```

The assistant is designed to support evidence-based research rather than generate unsupported financial conclusions.

---

## Getting Started

### Prerequisites

- Docker and Docker Compose.
- Python 3.12.
- Node.js 22.
- Git.
- API keys for Finnhub and FRED.
- Groq API key (optional, for the AI assistant).

### 1. Clone the repository

```bash
git clone <repository-url>
cd openquant
```

### 2. Configure the environment

```bash
cp .env.example .env
```

Configure the required API credentials and local service settings in `.env`.

Do not commit your `.env` file or API credentials.

### 3. Install Python dependencies

```bash
python -m pip install -e ".[dev]"
```

### 4. Start the data infrastructure

```bash
docker compose up -d \
  postgres \
  minio \
  redis \
  pgvector-db \
  opensearch \
  kafka \
  spark-master \
  spark-worker \
  airflow
```

### 5. Ingest financial data and build the lakehouse

```bash
make ingest ARGS="--source all --config config/symbols.yaml"

make lakehouse

make migrate
```

### 6. Run analytics, ML, and NLP workflows

```bash
make dbt-run
make dbt-test

python -m openquant.ml.features

python -m openquant.ml.leakage_audit

python -m openquant.ml.train

python -m openquant.nlp.pipeline
```

### 7. Start the API

```bash
uvicorn openquant.api.main:app --host 0.0.0.0 --port 8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 8. Start the frontend

In another terminal:

```bash
cd src/frontend

npm install

npm run dev
```

Open:

```text
http://localhost:3000
```

The frontend provides the dashboard, stock analysis, backtesting, and AI research assistant interfaces.

### 9. AI assistant (optional)

Start the vector database if it is not already running:

```bash
docker compose up -d pgvector-db
```

Configure `GROQ_API_KEY` in `.env`, then run:

```bash
python -m openquant.assistant.ingest
```

### 10. Production infrastructure and observability

The repository also includes production-oriented infrastructure configurations.

```bash
make docker-build

make compose-prod-up

make obs-up
```

The production overlay and observability stack are maintained separately from the basic local development workflow.

---

## Repository Structure

```text
openquant/
│
├── .github/
│   └── workflows/           # CI workflows
│
├── config/                  # Application and data configuration
│
├── dags/                    # Airflow orchestration
│
├── dbt/                     # Analytics engineering and data models
│
├── docker/                  # Dockerfiles and deployment configurations
│
├── docs/
│   ├── architecture/        # Architecture diagrams and documentation
│   ├── decisions/           # Architecture decision records
│   ├── database/            # Database documentation
│   ├── api/                 # API documentation
│   ├── ml/                  # Machine learning documentation
│   └── results/             # Experiment results
│
├── feature_store/           # Feast feature store
│
├── k8s/                     # Kubernetes configurations
│
├── mlartifacts/             # MLflow artifacts
│
├── migrations/              # Database migrations
│
├── monitoring/              # Prometheus, Grafana, Loki
│
├── scripts/                 # Operational and development scripts
│
├── spark_jobs/              # Spark batch and streaming jobs
│
├── src/
│   ├── openquant/
│   │   ├── ingestion/       # Financial data ingestion
│   │   ├── storage/         # Database and storage interfaces
│   │   ├── lakehouse/       # Lakehouse processing
│   │   ├── analytics/      # Analytical workflows
│   │   ├── nlp/             # Financial NLP
│   │   ├── ml/              # Machine learning
│   │   ├── backtest/        # Backtesting and quantitative research
│   │   ├── api/             # FastAPI backend
│   │   ├── assistant/       # AI research assistant
│   │   ├── advanced/        # Advanced research modules
│   │   └── shared/          # Shared configuration and utilities
│   │
│   └── frontend/            # Next.js application
│
├── superset/                # BI and dashboard configuration
│
├── terraform/               # Infrastructure as Code
│
├── traefik/                 # Reverse proxy configuration
│
├── tests/                   # Automated tests
│
├── docker-compose.yml       # Local development services
├── docker-compose.prod.yml  # Production-oriented overlay
├── Makefile                 # Development and operational commands
├── pyproject.toml           # Python project configuration
└── README.md
```

---

## Development Roadmap

OpenQuant is developed through a phased architecture and implementation roadmap.

| Phase | Area | Focus |
|---|---|---|
| 0 | Architecture | System design, project structure, configuration |
| 1 | Data Acquisition | Market, news, fundamental, and economic ingestion |
| 2 | Lakehouse | Bronze, Silver, and Gold data layers |
| 3 | Distributed Processing | Spark, Kafka, and Airflow |
| 4 | Analytics Engineering | dbt, dimensional models, and Superset |
| 5 | Financial NLP | FinBERT, spaCy, embeddings, and vector search |
| 6 | Machine Learning | Predictive models, temporal validation, and explainability |
| 7 | Quantitative Research | Backtesting, portfolio optimization, and risk |
| 8 | MLOps | MLflow, Feast, drift detection, and retraining |
| 9 | Backend | FastAPI, authentication, and API services |
| 10 | Frontend | Next.js, React, and interactive dashboards |
| 11 | AI Research Assistant | RAG, LLM integration, and tool calling |
| 12 | Infrastructure | Docker, Kubernetes, Traefik, and Terraform |
| 13 | Observability | Prometheus, Grafana, Loki, and OpenTelemetry |
| 14 | Testing and Security | Automated testing, CI, and security scanning |
| 15 | Advanced Research | HMM regimes, forecasting, pairs, and stress testing |
| 16 | Documentation and Release | Architecture documentation and project consolidation |

---

## CI and Security

OpenQuant uses GitHub Actions to automate code quality, testing, security checks, and Docker image validation.

### Continuous Integration

The CI pipeline includes:

| Check | Tool |
|---|---|
| Code linting | Ruff |
| Static type checking | mypy |
| Automated testing | pytest |
| Test coverage | pytest-cov |
| Dependency auditing | pip-audit |
| Secret detection | Gitleaks |
| Filesystem vulnerability scanning | Trivy |
| Container image build | Docker |
| Container vulnerability scanning | Trivy |

**Current CI status:** See the badge at the top of this README for the latest workflow result.

Security exceptions for unfixed vulnerabilities are documented and should be periodically reviewed. A passing scan does not mean every underlying dependency or operating-system vulnerability has been eliminated.

---

## Research Limitations

OpenQuant is a financial research, analytics, and simulation platform.

- Historical performance does not establish future profitability.
- Predictive models are evaluated against appropriate baselines.
- Temporal validation is essential to prevent information leakage.
- Model promotion is controlled by explicit evaluation criteria.
- The AI research assistant is read-only and does not provide investment advice.
- Retrieved information and generated research interpretations should be independently verified.

The project prioritizes reproducibility, temporal correctness, transparent evaluation, and responsible engineering over artificially impressive performance metrics.

---

## Project Philosophy

The central engineering principle behind OpenQuant is:

> Build an integrated system, not a collection of disconnected technologies.

Every data pipeline, database, processing engine, machine learning model, API, infrastructure component, and research interface should contribute to a coherent financial intelligence platform.

The objective is to demonstrate the complete engineering lifecycle:

**Design → Ingest → Process → Store → Analyze → Model → Evaluate → Deploy → Monitor → Research**

---

<p align="center">
  <strong>OpenQuant — Engineering an End-to-End Financial Intelligence Platform.</strong>
</p>

<p align="center">
  Built with Python, open-source technologies, quantitative research, and a focus on engineering correctness.
</p>
