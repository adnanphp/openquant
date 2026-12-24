# ADR-0004: Temporal validation is mandatory for all ML

- Status: Accepted

## Context
Financial ML is highly prone to look-ahead leakage. The existing stock
sentiment project reports ~92% MLP accuracy, which is suspicious for a
noisy financial target and must be audited.

## Decision
All model training and evaluation in OpenQuant MUST use:

1. Chronological train/validation/test splits (no random shuffling).
2. Walk-forward validation with expanding or rolling windows.
3. An `available_at` timestamp on every feature, checked against the
   prediction time.
4. Baseline comparisons (majority class, yesterday-direction).
5. Transaction-cost-aware out-of-sample evaluation.
6. A written leakage audit (`docs/ml/leakage_audit.md`) before any model
   is promoted to `Production` in the registry.

## Consequences
+ Trustworthy out-of-sample metrics.
+ The leakage audit becomes a portfolio artifact.
- More engineering effort per experiment.
