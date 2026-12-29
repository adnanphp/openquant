"""Financial entity extraction and ticker identification."""

from __future__ import annotations

import spacy

from openquant.nlp.config import NLPConfig
from openquant.shared.logging import get_logger

log = get_logger(__name__)

# Common ticker → company name aliases. Extend as needed.
TICKER_ALIASES: dict[str, list[str]] = {
    "AAPL": ["Apple", "Apple Inc"],
    "MSFT": ["Microsoft", "Microsoft Corp"],
    "NVDA": ["Nvidia", "NVIDIA"],
    "AMZN": ["Amazon", "Amazon.com"],
    "GOOGL": ["Google", "Alphabet", "Alphabet Inc"],
    "TSLA": ["Tesla", "Tesla Inc"],
}


class FinancialEntityExtractor:
    """Extract ORG/MONEY/PERCENT/EVENT entities and map to tickers."""

    def __init__(self, cfg: NLPConfig | None = None) -> None:
        self.cfg = cfg or NLPConfig()
        self.nlp = spacy.load(self.cfg.spacy_model)

    def extract(self, text: str) -> dict:
        doc = self.nlp(text)
        entities = []
        tickers: set[str] = set()

        for ent in doc.ents:
            if ent.label_ in ("ORG", "MONEY", "PERCENT", "PERSON", "GPE", "EVENT", "PRODUCT"):
                entities.append({"text": ent.text, "label": ent.label_})
                # ticker mapping: match entity text against aliases
                for ticker, aliases in TICKER_ALIASES.items():
                    if any(a.lower() in ent.text.lower() for a in aliases):
                        tickers.add(ticker)

        # fallback: direct ticker pattern (uppercase 1-5 letters)
        for token in doc:
            if token.text.isupper() and 1 <= len(token.text) <= 5 and token.text in TICKER_ALIASES:
                tickers.add(token.text)

        return {"entities": entities, "tickers": sorted(tickers)}
