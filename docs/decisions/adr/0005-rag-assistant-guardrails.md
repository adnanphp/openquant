# ADR-0005: AI research assistant is read-only, cited, non-advisory

- Status: Accepted

## Context
The assistant (Phase 11) answers questions over platform data. It must be
useful without overstating what models can know.

## Decision
- The assistant is **read-only**: it calls platform APIs and retrieves
  documents; it never writes data or executes trades.
- Every claim is labelled `[historical]`, `[model estimate]`, or
  `[interpretation]` and cites the source row/URL.
- It refuses personalized investment advice and refuses to present
  predictions as guaranteed outcomes.
- It runs on a local/open LLM (Ollama or HF) by default; external LLM
  APIs are opt-in and documented.
- Prompts and tool schemas are versioned in `assistant/prompts/`.

## Consequences
+ Safe, auditable assistant.
+ Clear separation of facts vs. estimates.
- Slightly more prompt engineering.
