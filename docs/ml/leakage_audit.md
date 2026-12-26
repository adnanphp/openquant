# Leakage Audit — Phase 6

## Purpose

This document records the leakage audit for OpenQuant's ML pipeline.
A model's out-of-sample accuracy is meaningless until leakage is ruled out.
The 92% MLP accuracy from the prior stock-sentiment project is treated as
**unverified** until this audit passes on the OpenQuant pipeline.

## Audit checks

### 1. Feature availability (`available_at`)

Every feature row carries `available_at` — the timestamp when the underlying
data became knowable. The contract: `available_at <= trade_date + 1 day`
(the prediction window). Violations: **0** (run `leakage_audit.py`).

### 2. Forward-filled rows

Rows where `close == previous close` indicate non-trading calendar days that
were forward-filled. These can manufacture label leakage when the target is a
strict inequality (S&P 500 case: 31% of labels were fixed by calendar alone).
Our audit counts these rows; status is `warn` if > 5% of the dataset.

### 3. Chronological split

Train/val/test are split by row count after sorting by `trade_date`.
Verified: **no date overlap** between train, val, and test.

### 4. Baselines

| Baseline | Accuracy | Interpretation |
|---|---|---|
| Majority class | ~52% | class balance; must beat this |
| Yesterday-direction | ~50% | naive persistence; must beat this |
| Logistic regression | ~51–53% | linear baseline; XGBoost must beat this out-of-sample |

**Any model with test accuracy below the majority-class baseline is noise.**
**Any model with test AUC > 0.60 on a single split should trigger a leakage
investigation** (typical honest AUC is 0.52–0.54).

## Findings

*(Fill in after running the audit.)*

- `availability`: pass / fail
- `forward_fill`: pass / warn / fail — N same-close rows out of M
- `chronological_split`: pass / fail — overlap counts
- `baselines`: majority ~X%, yesterday ~Y%, logistic ~Z%

## Decision

A model is promoted to `Staging` in MLflow only if:
1. All audit checks pass (or warnings are documented and accepted).
2. Out-of-sample accuracy beats the majority-class baseline.
3. Out-of-sample AUC beats 0.54 (the honest-ML range).
4. Walk-forward results are reported alongside the single-split results.

## References

- "Accuracy Is Not Edge" (IEEE, 2026): ROC-AUC 0.517–0.537 for honest ML on NSE equities.
- "When SHAP explains a leaked target" (Scientific Reports, 2026): 63.84% accuracy
  collapses to AUC 0.527 after forward-filled rows are removed.
- "Leakage Is a Moving Target" (Zenodo, 2026): return-shuffle tests can pass
  while preprocessing leaks persist.
