"""OpenQuant FastAPI application."""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from openquant.api.observability import setup_metrics, setup_tracing
from openquant.api.routers import analytics, assistant, auth, backtesting, models, sentiment, stocks

app = FastAPI(
    title="OpenQuant API",
    version="1.0.0",
    description="Financial intelligence & quantitative analytics platform",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.exception_handler(Exception)
async def _unhandled(request, exc):
    return JSONResponse(status_code=500, content={"detail": str(exc)})


app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ.get("FRONTEND_ORIGIN", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(stocks.router, prefix=API_PREFIX)
app.include_router(sentiment.router, prefix=API_PREFIX)
app.include_router(backtesting.router, prefix=API_PREFIX)
app.include_router(models.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(assistant.router, prefix=API_PREFIX)


@app.on_event("startup")
async def _startup() -> None:
    """Ensure API auth tables exist on startup."""
    from openquant.api.auth import metadata
    from openquant.storage.postgres import get_engine

    metadata.create_all(get_engine())


setup_metrics(app)
setup_tracing(app)


@app.get("/health", tags=["meta"])
async def health() -> dict:
    return {"status": "ok", "service": "openquant-api"}


@app.get("/contracts", tags=["meta"])
async def contract_status() -> dict:
    """Validate the Gold marts against their data contracts."""
    import polars as pl
    from sqlalchemy import text

    from openquant.advanced.contracts import validate_contract
    from openquant.storage.postgres import get_engine

    engine = get_engine()
    out = {}
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT symbol, trade_date, close, volume FROM analytics_marts.fact_stock_prices LIMIT 1000"
            )
        ).fetchall()
    df = pl.DataFrame(
        {
            "symbol": [r[0] for r in rows],
            "trade_date": [r[1] for r in rows],
            "close": [float(r[2]) if r[2] else None for r in rows],
            "volume": [int(r[3]) if r[3] else None for r in rows],
        }
    )
    out["fact_stock_prices"] = validate_contract(df, "fact_stock_prices")
    return out


@app.get("/ready", tags=["meta"])
async def ready() -> dict:
    from sqlalchemy import text

    from openquant.storage.postgres import get_engine

    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception as exc:
        return {"status": "not_ready", "detail": str(exc)}
