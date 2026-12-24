# OpenQuant — System Architecture

## 1. Purpose

OpenQuant is an end-to-end financial intelligence and quantitative analytics
platform. It ingests market, news, social, fundamental and economic data;
transforms it through a lakehouse; derives analytical, NLP and ML intelligence;
and exposes the results through APIs, dashboards and an AI research assistant.

## 2. Architectural principles

1. **Modular monolith first.** One deployable Python package with clear module
   boundaries. Split into services only when a real reason appears.
2. **Independently testable modules.** Every module has a narrow public
   interface and its own tests.
3. **Interfaces over implementations.** Connectors, storage, models and
   strategies are defined as protocols; concrete tech is swappable.
4. **Batch first, streaming when justified.** Daily market data does not need
   Kafka. Streaming is introduced in Phase 3 only where a live use case exists.
5. **Temporal correctness is mandatory for ML.** All feature pipelines and
   evaluations are chronological and leakage-audited.
6. **Every technology earns its place.** No tool enters the stack without a
   phase that needs it and a visible deliverable.

## 3. The eight layers + intelligence layer

| # | Layer | Responsibility | Primary tech |
|---|-------|----------------|--------------|
| 1 | Data Acquisition | Market, news, social, fundamentals, economic | Python, HTTPX, Pydantic |
| 2 | Data Engineering | ETL, Bronze/Silver/Gold, orchestration | Polars, Spark, Airflow, Kafka |
| 3 | Data Storage | Lakehouse, warehouse, time-series, cache, search | MinIO, Parquet, Delta, Postgres, Timescale, Redis, OpenSearch |
| 4 | Analytics Engineering | Dimensional models, KPIs, BI | dbt, Superset |
| 5 | AI & Machine Learning | NLP, sentiment, forecasting, DL | Transformers/FinBERT, scikit-learn, XGBoost, LightGBM, PyTorch |
| 6 | Quantitative Research | Backtesting, portfolios, risk | vectorbt, Backtrader, PyPortfolioOpt |
| 7 | Intelligence & Visualization | Dashboards, APIs, web app | FastAPI, Next.js |
| 8 | Production Infrastructure | Containers, orchestration, monitoring | Docker, K8s, Terraform, Prometheus, Grafana |
| + | **Intelligence Layer** | RAG research assistant, tool calling | LLM, embeddings, pgvector |

## 4. Data flow (high level)

```mermaid
flowchart TD
    subgraph ACQ[1. Data Acquisition]
        M[Market APIs]
        N[News / RSS / SEC]
        S[Social]
        F[Fundamentals]
        E[Economic / FRED]
    end

    subgraph DE[2. Data Engineering]
        C[Connectors]
        SCH[Airflow / Cron]
        SPK[Spark jobs]
        KFK[Kafka streaming]
    end

    subgraph ST[3. Data Storage]
        BR[(Bronze: raw)]
        SI[(Silver: clean)]
        GO[(Gold: analytical)]
        PG[(PostgreSQL / Timescale)]
        RD[(Redis)]
        OS[(OpenSearch)]
        MN[(MinIO)]
        DL[(Delta Lake)]
    end

    subgraph AE[4. Analytics Engineering]
        DBT[dbt models]
        KPI[Financial KPIs]
        SUP[Superset BI]
    end

    subgraph ML[5. AI & ML]
        NLP[FinBERT / spaCy]
        FS[Feature engineering]
        MOD[Models: XGBoost, LSTM, Transformer]
        SHAP[SHAP explainability]
    end

    subgraph QR[6. Quant Research]
        BT[Backtesting engine]
        PO[Portfolio optimization]
        RK[Risk: VaR, CVaR]
    end

    subgraph APP[7. Intelligence & Visualization]
        API[FastAPI]
        WEB[Next.js app]
        RAG[AI Research Assistant]
    end

    subgraph INF[8. Production Infrastructure]
        DCK[Docker / Compose]
        K8S[Kubernetes]
        OBS[Prometheus / Grafana / Loki]
    end

    M --> C
    N --> C
    S --> C
    F --> C
    E --> C
    SCH --> C
    C --> BR
    C --> PG
    BR --> SI
    SI --> GO
    SI --> SPK
    SPK --> GO
    KFK --> GO
    GO --> DBT
    GO --> NLP
    GO --> FS
    DBT --> PG
    DBT --> SUP
    NLP --> OS
    NLP --> FS
    FS --> MOD
    MOD --> SHAP
    MOD --> GO
    GO --> BT
    GO --> PO
    GO --> RK
    PG --> API
    GO --> API
    MOD --> API
    BT --> API
    PO --> API
    RK --> API
    RD --> API
    OS --> API
    API --> WEB
    API --> RAG
    RAG --> API
    DCK --> K8S
    K8S --> API
    K8S --> WEB
    OBS --> API
    MN --> BR
    MN --> SI
    MN --> GO
    DL --> GO
5. Request / response path (API → data)
6. Deployment topology (target)








7. Layer boundaries (module map)
text
src/openquant/
├── ingestion/     # Layer 1 — connectors and validation
├── storage/       # Layer 2/3 — Bronze/Silver/Gold writers, DB clients
├── analytics/     # Layer 4 — KPI computation, dbt-facing models
├── nlp/           # Layer 5 — preprocessing, FinBERT, NER, embeddings
├── ml/            # Layer 5 — features, training, evaluation, registry
├── backtest/      # Layer 6 — strategies, engine, portfolio, risk
├── api/           # Layer 7 — FastAPI routers and schemas
├── assistant/     # Intelligence layer — RAG + tool calling
└── shared/        # Cross-cutting: config, logging, protocols, errors
8. Out of scope for v1
Live brokerage execution (research and simulation only).

Personalized investment advice.

Real-time HFT streaming (batch + minute-level streaming is sufficient).

9. Related documents
component_diagram.md — module-level components

data_flow.md — detailed per-source data flow

infrastructure.md — deployment and DevOps target

../database/er_diagram.md — target schema

../api/api_specification.md — API contract

../decisions/adr/ — Architecture Decision Records
