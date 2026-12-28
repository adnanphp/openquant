"use client";

import Link from "next/link";
import { useStocks } from "@/hooks/queries";
import { AppShell } from "@/components/layout/AppShell";

export default function StocksPage() {
  const { data, isLoading, error } = useStocks();

  return (
    <AppShell>
      <div className="p-8">
        <h1 className="text-2xl font-semibold">Stocks</h1>
        {isLoading && <p className="mt-4 text-zinc-400">Loading…</p>}
        {error && <p className="mt-4 text-red-400">{String(error)}</p>}
        <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {data?.map((s) => (
            <Link key={s.symbol} href={`/stocks/${s.symbol}`}
              className="rounded-xl border border-zinc-800 bg-zinc-900 p-4 hover:border-emerald-700">
              <p className="font-mono text-lg text-emerald-400">{s.symbol}</p>
              <p className="text-xs text-zinc-500">{s.sector ?? "—"} · {s.industry ?? "—"}</p>
            </Link>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
