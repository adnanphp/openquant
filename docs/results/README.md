# Results Summary

## Data
- **Prices**: 18,064 rows (8 symbols × ~2,258 trading days), 2018-01 → 2026-12
- **News**: 1,991 articles scored (FinBERT), 96 symbol-days
- **Fundamentals**: 8 snapshots (latest per symbol)
- **Economic**: 2,698 observations across 5 FRED series (DGS10, CPIAUCSL, UNRATE, GDP, FEDFUNDS)
- **Features**: 18,056 rows in `ml_features` (31 columns)

## ML (Phase 6)
| Model | Test acc | Test AUC | WF acc | WF AUC |
|---|---|---|---|---|
| XGBoost | 0.506 | 0.507 | 0.511 ± 0.024 | 0.504 ± 0.016 |
| LightGBM | 0.500 | 0.508 | 0.512 ± 0.021 | 0.507 ± 0.012 |
| Majority | 0.521 | — | — | — |
| Yesterday | 0.500 | — | — | — |

**Neither model beats the majority baseline. Walk-forward AUC ~0.50.**
SHAP top features: vol_20d, macd, volume_zscore, ret_5d, ret_1d.

## Leakage audit
- availability: pass (0 violations)
- forward_fill: pass (24/18,056 = 0.13%)
- chronological_split: pass (zero overlap)
- baselines: majority 0.5205, yesterday 0.5004

## Quant research (Phase 7)
| Strategy | Symbol | Total return | Sharpe | Max DD | Trades |
|---|---|---|---|---|---|
| MA crossover | AAPL | 2.093 | 0.884 | −0.288 | 25 |
| MA crossover | MSFT | 0.738 | 0.503 | −0.414 | 22 |
| MA crossover | NVDA | 6.887 | 0.995 | −0.619 | 25 |

Portfolio max-Sharpe: AAPL 0.60 / MSFT 0.02 / NVDA 0.38, expected Sharpe 1.00.

Walk-forward: mean train Sharpe 1.36 → mean test Sharpe 0.76 (gap −0.60).
**Overfitting detected** — the full-period Sharpe overstates generalizable performance.

## MLOps (Phase 8)
- Promotion gate: `promoted=False` (AUC 0.5043 < 0.54, acc 0.5059 ≤ majority 0.5205)
- Drift: 6 usable columns, share 0.167, `dataset_drift: False`
- Retraining DAG: check_drift → retrain → promote (all executed)
- Model version 1 in Staging, `rejected_reason` tagged — no Production model

## AI assistant (Phase 11)
- Question: "What is the recent sentiment surrounding NVIDIA?"
- Tools: get_sentiment(NVDA, limit=10) → 3 positive / 6 neutral / 1 negative
- Average polarity +0.19 [historical calculation]
- 5 citations from pgvector (scores 0.689 → 0.653)
- Guardrails: read-only, no investment advice

## The portfolio narrative
This project demonstrates the **discipline** of honest ML: a leakage audit
that catches look-ahead, a promotion gate that blocks a model that doesn't
generalize, and walk-forward validation that exposes overfitting. The
"honest results" (AUC ~0.50, walk-forward gap −0.60) are more credible than
a 92% accuracy that hasn't been audited.
