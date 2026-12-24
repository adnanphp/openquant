# OpenQuant — Component Diagram

## 1. Module-level components

```mermaid
flowchart TB
    subgraph ingestion[ingestion/]
        IC[BaseConnector protocol]
        MC[MarketConnector]
        NC[NewsConnector]
        SC[SocialConnector]
        FC[FundamentalsConnector]
        EC[EconomicConnector]
        IC --> MC & NC & SC & FC & EC
    end

    subgraph storage[storage/]
        BZ[BronzeWriter]
        SZ[SilverTransformer]
        GZ[GoldWriter]
        PG[PostgresClient]
        TS[TimescaleClient]
        MN[MinIOClient]
        DL[DeltaClient]
        RD[RedisClient]
        OS[OpenSearchClient]
    end

    subgraph nlp[nlp/]
        PRE[Preprocessor]
        FIN[FinBERTScorer]
        NER[EntityExtractor]
        EMB[Embedder]
        PRE --> FIN
        PRE --> NER
        PRE --> EMB
    end

    subgraph ml[ml/]
        FE[FeatureEngineer]
        TR[Trainer]
        EV[Evaluator]
        REG[ModelRegistry]
        SH[SHAPExplainer]
        FE --> TR --> EV --> REG
        TR --> SH
    end

    subgraph backtest[backtest/]
        STR[Strategies]
        ENG[BacktestEngine]
        PORT[PortfolioOptimizer]
        RISK[RiskAnalyzer]
        STR --> ENG
        ENG --> PORT --> RISK
    end

    subgraph api[api/]
        ROUTERS[Routers v1]
        AUTH[Auth / JWT / RBAC]
        CACHE[Cache layer]
        ROUTERS --> AUTH
        ROUTERS --> CACHE
    end

    subgraph assistant[assistant/]
        RET[Retriever]
        TOOLS[Tool dispatcher]
        LLM[LLM client]
        RET --> LLM
        TOOLS --> LLM
    end

    MC --> BZ
    NC --> BZ
    SC --> BZ
    FC --> BZ
    EC --> BZ
    BZ --> SZ --> GZ
    SZ --> PG & TS
    GZ --> DL & MN
    GZ --> OS
    PG --> RD
    GZ --> nlp
    GZ --> FE
    GZ --> STR
    nlp --> api
    ml --> api
    backtest --> api
    assistant --> api
2. Interface contracts (protocols)
Every cross-module dependency is expressed as a Python Protocol in
src/openquant/shared/protocols.py. Concrete implementations are injected at
composition time (see ADR-0007 on dependency injection).

Protocol	Methods	Implementations
DataConnector	fetch(symbols, start, end) -> list[RawRecord]	Market/News/Social/Fundamentals/Economic
StorageWriter	write(layer, records) -> WriteResult	MinIO/Parquet/Delta/Postgres
ModelPredictor	predict(features) -> Prediction	XGB/LightGBM/PyTorch/Ensemble
Strategy	generate_signals(df) -> SignalSeries	MA/RSI/MACD/Sentiment/ML
Tool	name, schema, call(args) -> Evidence	Market/Sentiment/Predictions/Backtest
LLMClient	complete(prompt, tools) -> LLMResponse	Ollama / HF
3. Module ownership
Module	Owner concern	Phase introduced
ingestion/	Source-specific fetch + validate	Phase 1
storage/	Layer-specific persistence	Phase 2
analytics/	KPIs and dbt-facing logic	Phase 4
nlp/	Text → structured intelligence	Phase 5
ml/	Features → models → registry	Phase 6
backtest/	Strategies → portfolio → risk	Phase 7
api/	HTTP surface	Phase 9
assistant/	RAG + tool-calling	Phase 11
shared/	Cross-cutting concerns	Phase 0
