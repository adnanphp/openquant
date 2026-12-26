"""FinBERT sentiment scoring for financial news."""
from __future__ import annotations

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from openquant.nlp.config import NLPConfig
from openquant.shared.logging import get_logger

log = get_logger(__name__)


class FinBERTSentiment:
    """Score financial text as positive / neutral / negative with confidence."""

    def __init__(self, cfg: NLPConfig | None = None) -> None:
        self.cfg = cfg or NLPConfig()
        log.info("loading_finbert", model=self.cfg.finbert_model)
        self.tokenizer = AutoTokenizer.from_pretrained(self.cfg.finbert_model)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.cfg.finbert_model
        )
        self.model.eval()

    def score(self, text: str) -> dict[str, float | str]:
        """Return label + probability for a single text."""
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=self.cfg.max_text_length,
        )
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.nn.functional.softmax(logits, dim=-1)[0]

        # ProsusAI/finbert label order: positive, negative, neutral
        labels = ["positive", "negative", "neutral"]
        idx = int(probs.argmax().item())
        return {
            "label": labels[idx],
            "polarity": float(probs[0] - probs[1]),  # positive - negative
            "positive": float(probs[0]),
            "negative": float(probs[1]),
            "neutral": float(probs[2]),
            "confidence": float(probs[idx]),
        }
