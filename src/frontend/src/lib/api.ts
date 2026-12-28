export interface Stock {
  symbol: string;
  sector: string | null;
  industry: string | null;
}

export interface PriceBar {
  symbol: string;
  trade_date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  adj_close: number | null;
  volume: number | null;
  ret_1d: number | null;
}

export interface SentimentRow {
  external_id: string;
  symbol: string | null;
  published_at: string;
  label: string;
  polarity: number;
  confidence: number;
}

export interface BacktestResult {
  symbol: string;
  total_return: number;
  sharpe: number;
  max_drawdown: number;
  num_trades: number;
}

async function apiFetch<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export const api = {
  stocks: () => apiFetch<Stock[]>("/api/v1/stocks"),
  prices: (symbol: string, limit = 100) =>
    apiFetch<PriceBar[]>(`/api/v1/stocks/${symbol}/prices?limit=${limit}`),
  sentiment: (symbol: string, limit = 50) =>
    apiFetch<SentimentRow[]>(`/api/v1/sentiment/${symbol}?limit=${limit}`),
  marketOverview: () =>
    apiFetch<{ top_movers: { symbol: string; ret_1d: number }[]; total_price_rows: number }>(
      "/api/v1/analytics/market-overview"
    ),
  runBacktest: async (body: { strategy: string; symbols: string[]; fast: number; slow: number }) => {
    const res = await fetch("/api/v1/backtesting/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
    return res.json() as Promise<BacktestResult[]>;
  },
};
