# OpenQuant — API Specification (v1, stub)

Base URL: `/api/v1`

## 1. Conventions

- JSON request/response bodies
- Auth: `Authorization: Bearer <JWT>`
- Pagination: `?page=1&page_size=50`
- Filtering: `?symbol=NVDA&from=2024-01-01&to=2024-12-31`
- Errors: RFC 7807 problem+json
- Versioning: URL path (`/v1/`)
- OpenAPI docs auto-generated at `/docs` (Phase 9)

## 2. Endpoints (target)

### Auth
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Issue access + refresh tokens |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/logout` | Revoke refresh token |

### Users / admin
| Method | Path | Description |
|---|---|---|
| GET | `/users/me` | Current user |
| GET | `/admin/users` | List users (admin) |
| PATCH | `/admin/users/{id}` | Update role (admin) |

### Stocks & market data
| Method | Path | Description |
|---|---|---|
| GET | `/stocks` | List instruments |
| GET | `/stocks/{symbol}` | Instrument detail |
| GET | `/stocks/{symbol}/prices` | OHLCV history |
| GET | `/stocks/{symbol}/indicators` | Technical indicators |
| GET | `/market-data/indices` | Index data |

### News & sentiment
| Method | Path | Description |
|---|---|---|
| GET | `/financial-news` | List news |
| GET | `/financial-news/{id}` | Article detail |
| GET | `/stocks/{symbol}/news` | News for a symbol |
| GET | `/stocks/{symbol}/sentiment` | Sentiment time series |
| GET | `/sentiment/summary` | Sector/aggregate summary |
| GET | `/search?q=` | Full-text + semantic search |

### Predictions & models
| Method | Path | Description |
|---|---|---|
| GET | `/stocks/{symbol}/predictions` | Latest + historical predictions |
| GET | `/models` | Registered models |
| GET | `/models/{name}/versions` | Model versions |
| GET | `/models/{name}/metrics` | Model metrics |
| POST | `/predictions/explain` | SHAP explanation |

### Portfolios & risk
| Method | Path | Description |
|---|---|---|
| POST | `/portfolios` | Create portfolio |
| GET | `/portfolios/{id}` | Portfolio detail |
| GET | `/portfolios/{id}/risk` | VaR, CVaR, drawdown |
| POST | `/portfolios/{id}/optimize` | Run optimizer |

### Backtesting
| Method | Path | Description |
|---|---|---|
| POST | `/backtesting/run` | Run a backtest |
| GET | `/backtesting/{run_id}` | Backtest result |
| GET | `/backtesting` | List runs |

### Analytics
| Method | Path | Description |
|---|---|---|
| GET | `/analytics/market-overview` | Market summary |
| GET | `/analytics/sector-performance` | Sector KPIs |
| GET | `/analytics/data-quality` | DQ reports |

### Assistant (Phase 11)
| Method | Path | Description |
|---|---|---|
| POST | `/assistant/query` | Ask a research question |
| GET | `/assistant/sessions/{id}` | Conversation history |

### Health / meta
| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness |
| GET | `/ready` | Readiness |
| GET | `/metrics` | Prometheus (not under /v1) |

## 3. Example payloads

### `GET /api/v1/stocks/NVDA/prices?from=2024-01-01&to=2024-03-31`

```json
{
  "symbol": "NVDA",
  "currency": "USD",
  "interval": "1d",
  "data": [
    {"date": "2024-01-02", "open": 481.0, "high": 492.5, "low": 478.1,
     "close": 490.2, "adj_close": 489.9, "volume": 41230000}
  ],
  "meta": {"source": "alpha_vantage", "fresh_at": "2024-04-01T07:00:00Z"}
}
POST /api/v1/backtesting/run
json
{
  "strategy": "ma_crossover",
  "symbols": ["NVDA", "MSFT"],
  "start": "2022-01-01",
  "end": "2024-12-31",
  "params": {"fast": 20, "slow": 50},
  "costs": {"commission_bps": 5, "slippage_bps": 2}
}
Response:

json
{
  "run_id": "bt_20250101_abc123",
  "status": "completed",
  "metrics": {
    "total_return": 0.42,
    "annualized_return": 0.18,
    "sharpe": 1.21,
    "sortino": 1.65,
    "max_drawdown": -0.22,
    "win_rate": 0.56,
    "profit_factor": 1.4,
    "calmar": 0.82
  },
  "equity_curve_url": "/api/v1/backtesting/bt_20250101_abc123/equity"
}
Problem+JSON error
json
{
  "type": "https://openquant.local/problems/not-found",
  "title": "Symbol not found",
  "status": 404,
  "detail": "No instrument with symbol 'XXXX'",
  "instance": "/api/v1/stocks/XXXX"
}
4. Status codes
200 OK, 201 Created, 204 No Content

400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found

409 Conflict, 422 Validation Error, 429 Rate Limited

500 Internal Server Error, 503 Service Unavailable

5. Non-goals
Trading / order execution endpoints (out of scope v1)

Personalized investment advice endpoints (out of scope v1)
