# OpenQuant

[![OpenQuant CI](https://github.com/adnanphp/openquant/actions/workflows/ci.yml/badge.svg)](https://github.com/adnanphp/openquant/actions/workflows/ci.yml)


**End-to-end financial intelligence & quantitative analytics platform.**

Ingest market, news, social, fundamental and economic data → lakehouse → NLP → ML
→ quantitative research → APIs → full-stack app → AI research assistant.

> A portfolio-grade project demonstrating data engineering, ML with temporal
> correctness, quantitative research, and full-stack engineering.

---

## What OpenQuant does

| Capability | What it does |
|---|---|
| **Data acquisition** | Market prices (yfinance), news (Finnhub + RSS), fundamentals, economic indicators (FRED) — 18,000+ price rows, ~1,900 news articles, 5 FRED series |
| **Lakehouse** | Bronze (MinIO Parquet) → Silver (cleaned Parquet) → Gold (Delta on MinIO) + TimescaleDB hypertable + Redis cache |
| **Distributed processing** | Spark batch feature engineering (Delta on MinIO), Kafka KRaft streaming (producer → consumer → Postgres), Airflow DAG orchestration |
| **Analytics engineering** | dbt dimensional models (`dim_company`, `dim_date`, `fact_stock_prices`, `fact_economic`) with 9 tests |
| **Financial NLP** | FinBERT sentiment (1,991 articles scored), spaCy NER + ticker mapping, sentence-transformer embeddings, OpenSearch kNN |
| **ML with temporal correctness** | XGBoost + LightGBM + walk-forward validation (purged, embargo=1) + leakage audit + SHAP |
| **Quantitative research** | Backtesting engine (vectorbt + Backtrader), portfolio optimization (max-Sharpe/min-vol/risk-parity), risk analytics (VaR/CVaR/Monte Carlo) |
| **MLOps** | MLflow registry with promotion gates, Feast feature store, Evidently drift detection, Airflow retraining DAG |
| **Full-stack app** | FastAPI backend (JWT auth, Redis cache, OpenAPI), Next.js 15 frontend (dashboard, stock detail, backtesting) |
| **AI research assistant** | RAG + tool calling (Groq LLM, pgvector), citations with labels, read-only guardrails |

---

## Why it exists

This project combines the strongest capabilities of two prior projects —
**OpenBI** (data engineering, dbt, Superset, Airflow) and **Stock Sentiment**
(ingestion, FinBERT, MLP) — into one integrated platform that demonstrates
a realistic end-to-end financial data workflow.

The goal is not "implement many technologies." It is to build a system where
**every technology has a purpose, every component communicates with the others,
and the complete platform demonstrates the full lifecycle** — from raw data
to an evidence-based AI research report.

---

## Architecture

Nine layers: Data Acquisition → Data Engineering → Data Storage → Analytics
Engineering → AI & ML → Quantitative Research → MLOps → Full-Stack Application
→ AI Research Assistant.
┌─────────────────────────────────────────────────────────────────────────┐
│ Data Acquisition yfinance · Finnhub · RSS · FRED │
│ Data Engineering Spark · Kafka · Airflow · Polars · dbt │
│ Data Storage Postgres/Timescale · MinIO · Delta · Redis · OS │
│ Analytics Engineering dim/fact marts · KPIs · Superset │
│ AI & ML FinBERT · spaCy · XGBoost · LightGBM · PyTorch │
│ Quantitative Research vectorbt · Backtrader · PyPortfolioOpt │
│ MLOps MLflow · Feast · Evidently · Airflow │
│ Full-Stack App FastAPI · Next.js · JWT · Redis │
│ AI Assistant Groq LLM · pgvector · tool calling · RAG │
└─────────────────────────────────────────────────────────────────────────┘

text

See [`docs/architecture/system_architecture.md`](docs/architecture/system_architecture.md)
for the full Mermaid diagrams (8 layer diagrams, data flow, component, sequence).

---

## Technology stack

| Area | Technologies |
|---|---|
| **Ingestion** | Python, HTTPX, Pydantic, Polars, yfinance, Finnhub, FRED, RSS |
| **Lakehouse** | PostgreSQL 16, TimescaleDB, MinIO, Parquet, Delta Lake, Redis, OpenSearch |
| **Processing** | Apache Spark 3.5, Kafka KRaft, Spark Structured Streaming, Airflow 2.9 |
| **Analytics** | dbt, Superset, SQL |
| **NLP** | FinBERT, spaCy, sentence-transformers, NLTK, OpenSearch kNN |
| **ML** | scikit-learn, XGBoost, LightGBM, PyTorch, SHAP, MLflow, Feast, Evidently |
| **Quant** | vectorbt, Backtrader, PyPortfolioOpt, SciPy, hmmlearn, pytorch-forecasting |
| **Backend** | FastAPI, Pydantic, SQLAlchemy, Alembic, JWT, Redis, Prometheus |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, TanStack Query, Lightweight Charts, Recharts |
| **Assistant** | Groq LLM, pgvector, sentence-transformers, tool calling |
| **Infrastructure** | Docker, Compose, Traefik, Kind/Kubernetes, Terraform, GitHub Actions |
| **Observability** | Prometheus, Grafana, Loki, Promtail, OpenTelemetry |

---

## Key results

### ML — honest results with temporal validation

| Model | Walk-forward accuracy | Walk-forward AUC |
|---|---|---|
| XGBoost | 0.511 ± 0.024 | 0.504 ± 0.016 |
| LightGBM | 0.512 ± 0.021 | 0.507 ± 0.012 |
| **Majority-class baseline** | **0.5205** | — |

**Neither model beats the majority-class baseline out-of-sample.**
Walk-forward AUC ~0.50 is the honest range for daily equity direction prediction.
The prior project's 92% MLP did not survive the leakage audit — the promotion
gate correctly blocks it (AUC 0.5043 < 0.54).

### Leakage audit — passed

- **availability**: 0 violations (every feature's `available_at` ≤ prediction time)
- **forward_fill**: 24 / 18,056 rows (0.13%) — well under the 5% threshold
- **chronological_split**: zero date overlap (train max < val min < test min)
- **baselines**: majority 0.5205, yesterday-direction 0.5004

### Walk-forward backtest — overfitting detected

| Fold | Train Sharpe | Test Sharpe | Gap |
|---|---|---|---|
| 0 | 0.69 | 2.05 | +1.36 |
| 1 | 2.38 | 0.05 | **−2.33** |
| 2 | 1.04 | 0.92 | −0.11 |
| 3 | 1.55 | 0.31 | −1.24 |
| 4 | 1.11 | 0.57 | −0.54 |

Mean train Sharpe 1.36 → mean test Sharpe 0.76 (gap −0.60). Best parameters
change every fold — no stable pair. **The full-period Sharpe 0.88 overstates
generalizable performance.**

### MLOps — the gate protects production
promote_if_gate_passes: promoted=False
reasons: walk_forward_auc=0.5043 < 0.54, test_accuracy=0.5059 <= majority=0.5205
model version 1 in Staging with rejected_reason tags — no Production model

text

### AI assistant — evidence-based, cited
Q: "What is the recent sentiment surrounding NVIDIA?"
A: "Recent FinBERT sentiment for NVIDIA (NVDA) — 3 positive [historical source=...],
6 neutral [historical source=...], 1 negative [historical source=...].
Average polarity ≈ +0.19 [historical calculation].
Interpretation — the latest sentiment feed shows most commentary is neutral
with a noticeable positive minority. Aggregate suggests a slightly upbeat
market mood."
tool_calls: get_sentiment(NVDA, limit=10)
citations: 5 news articles from pgvector (scores 0.689 → 0.653)
guardrails: read_only=true, investment_advice=false

text

---

## How to run the platform locally

### Prerequisites
- Docker + Compose, Python 3.12, Node 22
- Free API keys: Finnhub, FRED, Groq (for the assistant)

### 1. Clone + install

```bash
git clone <repo> && cd openquant
cp .env.example .env          # fill API keys
.venv/bin/python -m pip install -e ".[dev]"
2. Start the data stack
bash
docker compose up -d postgres minio redis pgvector-db opensearch kafka spark-master spark-worker airflow
3. Ingest + build the lakehouse
bash
make ingest ARGS="--source all --config config/symbols.yaml"
make lakehouse
make migrate
4. dbt + ML + NLP
bash
make dbt-run && make dbt-test
.venv/bin/python -m openquant.ml.features
.venv/bin/python -m openquant.ml.leakage_audit
.venv/bin/python -m openquant.ml.train
.venv/bin/python -m openquant.nlp.pipeline
5. API + frontend
bash
# Terminal 1 — FastAPI
.venv/bin/uvicorn openquant.api.main:app --host 0.0.0.0 --port 8000

# Terminal 2 — Next.js
cd src/frontend && npm install && npm run dev
Open http://localhost:3000 — login test / testpass123, then
/dashboard, /stocks, /stocks/AAPL, /backtesting, /assistant.

6. Assistant (optional)
bash
docker compose up -d pgvector-db
.venv/bin/python -m openquant.assistant.ingest
# set GROQ_API_KEY in .env
7. Production overlay + observability
bash
make docker-build
make compose-prod-up
make obs-up
# Traefik at http://localhost, Grafana at http://localhost:3001 (admin/admin)
Repository layout
text
openquant/
├── docs/                    # architecture, database, api, ADRs, ml, results, screenshots
├── src/openquant/           # modular monolith
│   ├── ingestion/ storage/  # Phase 1-2
│   ├── lakehouse/           # Phase 2
│   ├── analytics/ nlp/ ml/  # Phase 4-6
│   ├── backtest/            # Phase 7
│   ├── api/                 # Phase 9
│   ├── assistant/           # Phase 11
│   ├── advanced/            # Phase 15
│   └── shared/              # config, logging, protocols, errors
├── src/frontend/            # Next.js 15 app (Phase 10)
├── dbt/                     # Phase 4
├── spark_jobs/ dags/        # Phase 3
├── feature_store/           # Phase 8
├── docker/ traefik/ k8s/    # Phase 12
├── terraform/               # Phase 12
├── monitoring/              # Phase 13
├── tests/                   # Phase 14 (api, ml, data, e2e)
├── scripts/                 # CLI entrypoints
├── config/                  # symbols.yaml
├── pyproject.toml Makefile  # Phase 0
└── README.md                # this file
Scope boundary
OpenQuant is a research and simulation platform. Historical backtesting
and predictive models do not establish future profitability. The AI assistant
is read-only, cites every claim, and does not give investment advice.
See docs/decisions/adr/ for the architectural decisions.

Phase map
Phase 0 Architecture · 1 Data Acquisition · 2 Lakehouse · 3 Spark/Kafka/Airflow
· 4 dbt/Superset · 5 NLP · 6 ML · 7 Quant Research · 8 MLOps · 9 Backend
· 10 Frontend · 11 AI Assistant · 12 Infrastructure · 13 Observability
· 14 Testing/Security · 15 Advanced Research · 16 Documentation/Release
