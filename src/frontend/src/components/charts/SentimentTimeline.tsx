"use client";

import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import type { SentimentRow } from "@/lib/api";

export function SentimentTimeline({ data }: { data: SentimentRow[] }) {
  const points = data
    .slice()
    .reverse()
    .map((r) => ({
      date: r.published_at.slice(0, 10),
      polarity: r.polarity,
      confidence: r.confidence,
    }));

  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={points}>
        <XAxis dataKey="date" stroke="#52525b" fontSize={11} tickLine={false} />
        <YAxis domain={[-1, 1]} stroke="#52525b" fontSize={11} tickLine={false} />
        <Tooltip contentStyle={{ backgroundColor: "#18181b", border: "1px solid #3f3f46", borderRadius: "8px" }} />
        <Line type="monotone" dataKey="polarity" stroke="#10b981" strokeWidth={2} dot={false} />
        <Line type="monotone" dataKey="confidence" stroke="#71717a" strokeWidth={1} dot={false} strokeDasharray="4 4" />
      </LineChart>
    </ResponsiveContainer>
  );
}
