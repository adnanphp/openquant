"use client";

import { useParams } from "next/navigation";
import { usePrices, useSentiment } from "@/hooks/queries";
import { AppShell } from "@/components/layout/AppShell";
import { CandlestickChart } from "@/components/charts/CandlestickChart";
import { SentimentTimeline } from "@/components/charts/SentimentTimeline";

export default function StockDetailPage() {
  const params = useParams<{ symbol: string }>();
  const symbol = (params.symbol as string).toUpperCase();
  const prices = usePrices(symbol, 250);
  const sentiment = useSentiment(symbol, 50);

  return (
    <AppShell>
      <div className="p-8">
        <h1 className="text-2xl font-semibold font-mono">{symbol}</h1>
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="rounded-xl border border-zinc-800 bg-zinc-900 p-4">
            <h2 className="mb-2 text-sm font-medium text-zinc-400">Price (1Y)</h2>
            {prices.data ? <CandlestickChart data={prices.data} /> : <p className="text-zinc-500">Loading…</p>}
          </div>
          <div className="rounded-xl border border-zinc-800 bg-zinc-900 p-4">
            <h2 className="mb-2 text-sm font-medium text-zinc-400">Sentiment (FinBERT)</h2>
            {sentiment.data ? <SentimentTimeline data={sentiment.data} /> : <p className="text-zinc-500">Loading…</p>}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
