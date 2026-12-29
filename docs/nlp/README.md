# Financial NLP

## Pipeline (Phase 5)
- FinBERT sentiment (ProsusAI/finbert) — positive/negative/neutral + polarity + confidence
- spaCy NER + ticker alias mapping — company/ticker extraction
- sentence-transformers all-MiniLM-L6-v2 (384-dim) — semantic embeddings
- OpenSearch index `openquant_news` — full-text + kNN

## Results
- 1,991 articles scored (1,991 sentiment rows in `public.sentiment_scores`)
- OpenSearch index: full-text + 384-dim kNN
- Semantic search: NVIDIA query → 3 NVIDIA-related articles (scores 0.706 → 0.664)

## Key files
- `nlp/sentiment.py`, `nlp/entities.py`, `nlp/embeddings.py`, `nlp/opensearch_index.py`
- `nlp/pipeline.py` — orchestrates Silver news → sentiment + entities + embeddings
