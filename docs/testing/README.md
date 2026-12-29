# Testing, Security & Quality (Phase 14)

## Backend tests
- pytest + pytest-xdist + pytest-cov
- `tests/api/` — TestClient with dependency_overrides (auth bypass)
- `tests/ml/` — leakage audit, chronological split, promotion gate
- `tests/data/` — pandera schema validation

## Frontend tests
- Playwright E2E: auth.setup (storageState) → authenticated (dashboard, stock
  detail, backtest) + unauthenticated (login redirect)
- `src/frontend/e2e/`

## Security (OWASP Top 10)
- A01: auth required on assistant; RBAC `require_role`
- A04: `extra="forbid"` on request models (mass assignment)
- A05: CORS allowlist (`FRONTEND_ORIGIN`)
- A07: login rate limit (5/min/IP), generic error messages

## CI (GitHub Actions)
- lint (ruff) → mypy → pytest + coverage → pip-audit + gitleaks + trivy fs
  → docker build + trivy image
