"use client";

import { useMarketOverview } from "@/hooks/queries";
import { AppShell } from "@/components/layout/AppShell";

export default function DashboardPage() {
  const { data, isLoading, error } = useMarketOverview();

  if (isLoading) return <AppShell><p className="p-8 text-zinc-400">Loading market overview…</p></AppShell>;
  if (error) return <AppShell><p className="p-8 text-red-400">Failed to load: {String(error)}</p></AppShell>;

  return (
    <AppShell>
      <div className="p-8">
        <h1 className="text-2xl font-semibold">Market Overview</h1>
        <p className="mt-1 text-sm text-zinc-500">
          {data?.total_price_rows.toLocaleString()} price rows across the Gold layer
        </p>
        <div className="mt-6 rounded-xl border border-zinc-800 bg-zinc-900 p-6">
          <h2 className="text-lg font-medium">Top Movers</h2>
          <ul className="mt-4 space-y-2">
            {data?.top_movers.map((m) => (
              <li key={m.symbol} className="flex items-center justify-between border-b border-zinc-800 pb-2">
                <span className="font-mono text-emerald-400">{m.symbol}</span>
                <span className={m.ret_1d >= 0 ? "text-emerald-400" : "text-red-400"}>
                  {(m.ret_1d * 100).toFixed(2)}%
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </AppShell>
  );
}
