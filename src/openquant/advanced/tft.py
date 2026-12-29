"""Temporal Fusion Transformer for multi-horizon return forecasting.

Uses pytorch-forecasting's TemporalFusionTransformer — attention over time
and features, with interpretable variable importance.
"""
from __future__ import annotations

import warnings
from datetime import datetime

import pandas as pd
import polars as pl
from pytorch_forecasting import TemporalFusionTransformer, TimeSeriesDataSet
from pytorch_forecasting.data import GroupNormalizer
from pytorch_forecasting.metrics import QuantileLoss

from openquant.shared.logging import get_logger

log = get_logger(__name__)
warnings.filterwarnings("ignore")


def prepare_tft_frame(df: pl.DataFrame) -> pd.DataFrame:
    """Convert the Gold feature frame to the TFT long format.

    df: columns [symbol, trade_date, close, ret_1d, vol_20d, rsi_14, sentiment_mean]
    Returns a pandas DataFrame with time_idx, group_ids, known/unknown reals.
    """
    pdf = df.to_pandas().sort_values(["symbol", "trade_date"]).reset_index(drop=True)
    pdf["trade_date"] = pd.to_datetime(pdf["trade_date"])
    pdf["time_idx"] = pdf.groupby("symbol").cumcount()
    pdf["symbol"] = pdf["symbol"].astype(str)
    pdf["month"] = pdf["trade_date"].dt.month.astype(str)
    pdf["day_of_week"] = pdf["trade_date"].dt.dayofweek.astype(str)
    # TFT target: next-day return (shift -1 within symbol)
    pdf["target"] = pdf.groupby("symbol")["ret_1d"].shift(-1)
    return pdf.dropna(subset=["target"])


def build_tft_dataset(
    pdf: pd.DataFrame,
    max_encoder_length: int = 60,
    max_prediction_length: int = 5,
) -> tuple[TimeSeriesDataSet, TimeSeriesDataSet]:
    """Build train/val TimeSeriesDataSet objects."""
    training_cutoff = pdf["time_idx"].max() - max_prediction_length

    training = TimeSeriesDataSet(
        pdf[pdf["time_idx"] <= training_cutoff],
        time_idx="time_idx",
        target="target",
        group_ids=["symbol"],
        min_encoder_length=max_encoder_length // 2,
        max_encoder_length=max_encoder_length,
        min_prediction_length=1,
        max_prediction_length=max_prediction_length,
        static_categoricals=["symbol"],
        time_varying_known_categoricals=["month", "day_of_week"],
        time_varying_unknown_reals=["ret_1d", "vol_20d", "rsi_14", "sentiment_mean"],
        target_normalizer=GroupNormalizer(groups=["symbol"], transformation="softplus"),
        add_relative_time_idx=True,
        add_target_scales=True,
        add_encoder_length=True,
    )
    validation = TimeSeriesDataSet.from_dataset(
        training, pdf, predict=True, stop_randomization=True
    )
    return training, validation


def train_tft(training: TimeSeriesDataSet, validation: TimeSeriesDataSet, max_epochs: int = 10) -> TemporalFusionTransformer:
    """Train a small TFT (CPU-friendly)."""
    from pytorch_lightning import Trainer

    train_loader = training.to_dataloader(train=True, batch_size=64, num_workers=0)
    val_loader = validation.to_dataloader(train=False, batch_size=64, num_workers=0)

    tft = TemporalFusionTransformer.from_dataset(
        training,
        learning_rate=0.03,
        hidden_size=16,
        attention_head_size=4,
        dropout=0.1,
        hidden_continuous_size=8,
        output_size=7,  # 7 quantiles
        loss=QuantileLoss(),
        log_interval=10,
        reduce_on_plateau_patience=4,
    )
    trainer = Trainer(max_epochs=max_epochs, accelerator="cpu", enable_progress_bar=False)
    trainer.fit(tft, train_dataloaders=train_loader, val_dataloaders=val_loader)
    log.info("tft_trained", epochs=max_epochs)
    return tft
