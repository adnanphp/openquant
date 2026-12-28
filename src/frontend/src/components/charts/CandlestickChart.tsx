"use client";

import { useEffect, useRef } from "react";
import { createChart, CandlestickSeries, HistogramSeries } from "lightweight-charts";
import type { PriceBar } from "@/lib/api";

export function CandlestickChart({ data }: { data: PriceBar[] }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!ref.current || !data.length) return;
    const chart = createChart(ref.current, {
      height: 360,
      layout: { background: { color: "#18181b" }, textColor: "#a1a1aa" },
      grid: { vertLines: { color: "#27272a" }, horzLines: { color: "#27272a" } },
      timeScale: { borderColor: "#27272a" },
    });

    const candles = chart.addSeries(CandlestickSeries, {
      upColor: "#10b981", downColor: "#ef4444",
      wickUpColor: "#10b981", wickDownColor: "#ef4444",
    });
    const sorted = data.slice().reverse();
    candles.setData(
      sorted.map((b) => ({
        time: b.trade_date as any,
        open: b.open ?? 0, high: b.high ?? 0, low: b.low ?? 0, close: b.close ?? 0,
      }))
    );

    const volume = chart.addSeries(HistogramSeries, {
      priceFormat: { type: "volume" }, priceScaleId: "",
    });
    volume.setData(
      sorted.map((b) => ({
        time: b.trade_date as any,
        value: b.volume ?? 0,
        color: (b.close ?? 0) >= (b.open ?? 0) ? "#10b98155" : "#ef444455",
      }))
    );

    return () => chart.remove();
  }, [data]);

  return <div ref={ref} />;
}
