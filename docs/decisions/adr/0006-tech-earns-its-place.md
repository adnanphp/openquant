# ADR-0006: Every technology earns its place

- Status: Accepted

## Context
The roadmap names ~40 technologies. Installing all of them produces a
resume-driven system that is hard to run and debug.

## Decision
A technology is added to the stack only when:

1. A phase has a concrete need for it.
2. It produces a visible deliverable (table, endpoint, dashboard, metric).
3. It is documented in the phase's README and (where a real choice
   exists) in an ADR.

Where the roadmap lists redundant tools, pick one and document the choice:

| Redundant pair | Choice | Reason |
|---|---|---|
| PyTorch vs TensorFlow | PyTorch | Dominant in research; simpler API |
| pgvector vs Qdrant vs Chroma | pgvector (Phase 11) | Fewer moving parts; Postgres already present; OpenSearch covers news kNN |
| Spark vs Pandas | Spark used for feature engineering; ADR notes Pandas would suffice at 8-ticker scale | Demonstrates judgment |

## Consequences
+ A lean, explainable stack.
+ Interviewers see deliberate engineering choices.
- Some listed tools are intentionally deferred; tracked in the phase table.
