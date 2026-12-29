# Frontend (Phase 10)

## Stack
- Next.js 15 (App Router) + React 19 + TypeScript + Tailwind CSS
- TanStack Query (server state) + Zustand (UI state)
- TradingView Lightweight Charts (candlestick + volume) + Recharts (sentiment)
- httpOnly JWT cookies + middleware route protection

## Pages
- `/login`, `/register` — auth
- `/dashboard` — market overview (top movers)
- `/stocks` — symbol list
- `/stocks/[symbol]` — candlestick + sentiment timeline
- `/backtesting` — run MA crossover + results table
- `/assistant` — chat UI (Phase 11 extension)

## API proxy
- `next.config.ts` rewrites `/api/*` → `http://api:8000` (no CORS)
- Standalone output for Docker

## Verified
- login `test/testpass123` → `/dashboard` shows 18,064 price rows + 8 top movers
