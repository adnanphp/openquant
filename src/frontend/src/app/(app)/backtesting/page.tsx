"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { api, BacktestResult } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";

export default function BacktestingPage() {
  const [symbols, setSymbols] = useState("AAPL,MSFT,NVDA");
  const mutation = useMutation({
    mutationFn: (body: { strategy: string; symbols: string[]; fast: number; slow: number }) =>
      api.runBacktest(body),
  });

  function run() {
    mutation.mutate({
      strategy: "ma_crossover",
      symbols: symbols.split(",").map((s) => s.trim().toUpperCase()).filter(Boolean),
      fast: 20,
      slow: 50,
    });
  }

  return (
    <AppShell>
      <div className="p-8">
        <h1 className="text-2xl font-semibold">Backtesting</h1>
        <div className="mt-4 flex gap-2">
          <input value={symbols} onChange={(e) => setSymbols(e.target.value)}
            className="w-64 rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-2 font-mono text-sm" />
          <button onClick={run} disabled={mutation.isPending}
            className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium hover:bg-emerald-500 disabled:opacity-50">
            {mutation.isPending ? "Running…" : "Run MA Crossover"}
          </button>
        </div>
        {mutation.error && <p className="mt-4 text-red-400">{String(mutation.error)}</p>}
        {mutation.data && (
          <table className="mt-6 w-full text-sm">
            <thead>
              <tr className="border-b border-zinc-800 text-left text-zinc-400">
                <th className="py-2">Symbol</th><th>Total Return</th><th>Sharpe</th><th>Max DD</th><th>Trades</th>
              </tr>
            </thead>
            <tbody>
              {mutation.data.map((r: BacktestResult) => (
                <tr key={r.symbol} className="border-b border-zinc-800/50">
                  <td className="py-2 font-mono text-emerald-400">{r.symbol}</td>
                  <td>{(r.total_return * 100).toFixed(2)}%</td>
                  <td>{r.sharpe.toFixed(2)}</td>
                  <td>{(r.max_drawdown * 100).toFixed(2)}%</td>
                  <td>{r.num_trades}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </AppShell>
  );
}
