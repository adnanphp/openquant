from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("openquant-verify-gold")
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin")
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .getOrCreate()
)

for table in ("daily_returns_spark", "indicators_spark"):
    df = spark.read.format("delta").load(f"s3a://openquant-gold/{table}")
    print(f"{table} rows: {df.count()}")
    df.show(3, truncate=False)

spark.stop()
