"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function useStocks() {
  return useQuery({ queryKey: ["stocks"], queryFn: api.stocks });
}

export function usePrices(symbol: string, limit = 100) {
  return useQuery({
    queryKey: ["prices", symbol, limit],
    queryFn: () => api.prices(symbol, limit),
    enabled: !!symbol,
  });
}

export function useSentiment(symbol: string, limit = 50) {
  return useQuery({
    queryKey: ["sentiment", symbol, limit],
    queryFn: () => api.sentiment(symbol, limit),
    enabled: !!symbol,
  });
}

export function useMarketOverview() {
  return useQuery({ queryKey: ["market-overview"], queryFn: api.marketOverview });
}
