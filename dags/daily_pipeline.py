"""OpenQuant daily pipeline: ingest -> lakehouse -> batch Spark features."""
from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator

default_args = {
    "owner": "openquant",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="openquant_daily_pipeline",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="0 6 * * *",
    catchup=False,
) as dag:

    ingest = BashOperator(
        task_id="ingest_all",
        bash_command=(
            "cd /opt/airflow && "
            "python scripts/ingest.py --source all --config config/symbols.yaml"
        ),
    )

    lakehouse = BashOperator(
        task_id="lakehouse_build",
        bash_command="cd /opt/airflow && python scripts/run_lakehouse.py --step all",
    )

    spark_batch = SparkSubmitOperator(
        task_id="spark_batch_features",
        application="/opt/airflow/spark_jobs/feature_engineering.py",
        conn_id="spark_default",
        name="openquant-batch-features",
        packages=(
            "io.delta:delta-spark_2.12:3.2.0,"
            "org.apache.hadoop:hadoop-aws:3.3.4"
        ),
        conf={
            "spark.executor.memory": "1g",
            "spark.driver.memory": "1g",
            "spark.driver.host": "172.23.0.8",
            "spark.driver.bindAddress": "0.0.0.0",
            "spark.hadoop.fs.s3a.endpoint": "http://minio:9000",
            "spark.hadoop.fs.s3a.access.key": "minioadmin",
            "spark.hadoop.fs.s3a.secret.key": "minioadmin",
            "spark.hadoop.fs.s3a.path.style.access": "true",
            "spark.hadoop.fs.s3a.connection.ssl.enabled": "false",
            "spark.sql.extensions": "io.delta.sql.DeltaSparkSessionExtension",
            "spark.sql.catalog.spark_catalog": "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        },
        env_vars={"PYTHONPATH": "/opt/airflow/src"},
        verbose=True,
    )

    ingest >> lakehouse >> spark_batch
