# ADR-0009: Social sentiment deferred

- Status: Accepted
- Date: 2026-12-24

## Context
The Phase 1 roadmap lists social sentiment ingestion (Reddit, financial
communities). Reddit's API requires OAuth and imposes strict terms of
service around programmatic collection. A fragile scraper is worse than
no scraper: it breaks silently, violates ToS, and cannot be defended in
a portfolio review.

## Decision
Defer live social scraping. Phase 5 (Financial NLP) will use public
academic/archival sentiment datasets (e.g. Sentiment140, StockTwits
public archives) instead of live Reddit ingestion. The `BaseConnector`
protocol already accommodates a social connector if a compliant source
is identified later.

## Consequences
+ No fragile scraper; ToS risk avoided.
+ Phase 5 still has sentiment data via datasets.
- No real-time social signal in v1.
