
User Guide
Quick start
http://localhost:3000 → redirects to /login

Sign in with test / testpass123 (or register)

/dashboard — market overview, top movers

/stocks — the 8-instrument watchlist

/stocks/AAPL — candlestick chart + sentiment timeline

/backtesting — run MA crossover, see metrics table

/assistant — ask a research question (e.g. "What is the recent sentiment
surrounding NVIDIA?")

The assistant
Answers are labelled [historical] (facts), [model estimate] (ML output),
[interpretation] (synthesis)

Citations show the source articles (pgvector semantic search)

Read-only; no investment advice

Interpreting the results
ML walk-forward AUC ~0.50 → the model does not beat the majority baseline

The promotion gate blocks the model — that is the correct behavior

Backtest walk-forward shows overfitting (train Sharpe 1.36 → test 0.76)

These are honest results; the pipeline discipline is the deliverable
