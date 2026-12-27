from datetime import timedelta

from feast import FeatureView, Field, FileSource
from feast.types import Float32, Int64

from entities import symbol

prices_source = FileSource(
    path="../data/features.parquet",
    timestamp_field="event_timestamp",
    created_timestamp_column="created_at",
)

price_features = FeatureView(
    name="price_features",
    entities=[symbol],
    ttl=timedelta(days=1),
    schema=[
        Field(name="ret_1d", dtype=Float32),
        Field(name="ret_5d", dtype=Float32),
        Field(name="vol_20d", dtype=Float32),
        Field(name="rsi_14", dtype=Float32),
        Field(name="macd", dtype=Float32),
        Field(name="volume_zscore", dtype=Float32),
        Field(name="sentiment_mean", dtype=Float32),
    ],
    source=prices_source,
    online=True,
)
