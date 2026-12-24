"""Spark job: read Silver Parquet from MinIO, write Gold Delta tables.

Equivalent to lakehouse/gold.py but via Spark (distributed).
Run via spark-submit with --packages for S3A + Delta JARs.
"""
from __future__ import annotations

import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def main() -> int:
    spark = (
        SparkSession.builder
        .appName("openquant-feature-engineering")
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
        .config("spark.hadoop.fs.s3a.access.key", os.environ.get("MINIO_ACCESS_KEY", "minioadmin"))
        .config("spark.hadoop.fs.s3a.secret.key", os.environ.get("MINIO_SECRET_KEY", "minioadmin"))
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .getOrCreate()
    )

    # Read Silver prices from MinIO
    prices = spark.read.parquet("s3a://openquant-silver/prices/prices.parquet")
    print(f"Silver prices rows: {prices.count()}")

    # Compute daily returns (window over symbol, ordered by trade_date)
    from pyspark.sql.window import Window

    w = Window.partitionBy("symbol").orderBy("trade_date")
    returns = (
        prices
        .withColumn("ret_1d", F.col("close") / F.lag("close").over(w) - 1)
        .filter(F.col("ret_1d").isNotNull())
    )

    # Write Gold Delta to MinIO (s3a path)
    returns.write.format("delta").mode("overwrite").save(
        "s3a://openquant-gold/daily_returns_spark"
    )
    print(f"Gold daily_returns_spark rows: {returns.count()}")

    # Indicators: SMA 20/50
    ind = (
        prices
        .withColumn("sma_20", F.avg("close").over(w.rowsBetween(-19, 0)))
        .withColumn("sma_50", F.avg("close").over(w.rowsBetween(-49, 0)))
    )
    ind.write.format("delta").mode("overwrite").save(
        "s3a://openquant-gold/indicators_spark"
    )
    print(f"Gold indicators_spark rows: {ind.count()}")

    spark.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
