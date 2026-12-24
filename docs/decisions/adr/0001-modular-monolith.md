# ADR-0001: Modular monolith over microservices

- Status: Accepted
- Date: 2025-01-01
- Deciders: OpenQuant team

## Context
OpenQuant spans eight layers and 16 phases. Microservices would multiply
deployment, networking, observability and testing overhead before any
domain boundary is proven.

## Decision
Build a **modular monolith**: one Python package `openquant` with strict
module boundaries (`ingestion`, `storage`, `analytics`, `nlp`, `ml`,
`backtest`, `api`, `assistant`, `shared`). Cross-module calls go through
`Protocol` interfaces in `shared/protocols.py`. Split a module into a
service only when one of these is true:

1. Independent scaling requirement (e.g., model inference).
2. Independent deployment cadence.
3. Separate team ownership.

## Consequences
+ Fast iteration, single test suite, easy local dev.
+ Boundaries are enforceable via import-linter.
- Risk of tangling; mitigated by protocols and code review.
- A later split costs some refactoring.

## Alternatives considered
- Microservices from day 1: rejected (premature).
- Single unstructured script: rejected (unmaintainable).
