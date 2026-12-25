"""Spark Structured Streaming: Kafka market-prices -> Delta on MinIO.

Checkpoint is REQUIRED — without it, restarting the job re-reads from
earliest or latest and duplicates/loses data.
"""
from __future__ import annotations

import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json
from pyspark.sql.types import DateType, DoubleType, LongType, StringType, StructField, StructType

SCHEMA = StructType([
    StructField("symbol", StringType(), True),
    StructField("trade_date", DateType(), True),
    StructField("close", DoubleType(), True),
    StructField("volume", LongType(), True),
])


def main() -> None:
    spark = (
        SparkSession.builder
        .appName("openquant-stream-prices")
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

    raw = (
        spark.readStream
        .format("kafka")
        .option("kafka.bootstrap.servers", "kafka:9092")  # internal Docker network name
        .option("subscribe", "market-prices")
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
        .load()
    )

    parsed = (
        raw.selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), SCHEMA).alias("data"))
        .select("data.*")
    )

    query = (
        parsed.writeStream
        .format("delta")
        .outputMode("append")
        .option("checkpointLocation", "s3a://openquant-gold/checkpoints/streaming_prices")
        .option("path", "s3a://openquant-gold/streaming_prices_delta")
        .trigger(processingTime="10 seconds")
        .start()
    )

    query.awaitTermination()


if __name__ == "__main__":
    main()
