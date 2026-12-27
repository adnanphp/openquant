FROM apache/airflow:2.9.3

USER root

RUN apt-get update && \
    apt-get install -y --no-install-recommends openjdk-17-jdk-headless libgomp1 && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

USER airflow

ENV PIP_DEFAULT_TIMEOUT=1800
ENV PIP_RETRIES=5

# Pin apache-airflow to the base image version so pip cannot upgrade/downgrade it
RUN pip install --no-cache-dir \
    "apache-airflow==2.9.3" \
    "apache-airflow-providers-apache-spark==5.2.1" \
    pyspark==3.5.10

RUN pip install --no-cache-dir \
    "apache-airflow==2.9.3" \
    structlog httpx pydantic-settings sqlalchemy "psycopg[binary]" psycopg2-binary \
    polars minio redis deltalake pyarrow kafka-python pyyaml yfinance pandas tenacity \
    python-dotenv alembic

# Phase 8: ML deps for the retraining DAG.
# Pins: pandas==2.3.3 (evidently 0.7.23 imports pandas.core.dtypes.common
#   .infer_dtype_from_object which pandas 3.x removed),
# numpy==2.3.3 (ABI match with pandas 2.3.3),
# scipy>=1.15 (numpy 2.3.3 removed np.long; scipy 1.14 still references it).
RUN pip install --no-cache-dir \
    "apache-airflow==2.9.3" \
    mlflow \
    evidently \
    scikit-learn \
    xgboost \
    lightgbm \
    shap \
    packaging \
    "pandas==2.3.3" \
    "numpy==2.3.3" \
    "scipy>=1.15,<1.19"

# Fix Spark standalone master URL construction in provider 5.2.1.
# Without this, --master becomes "spark-master:7077" (no spark:// scheme)
# and Spark fails with "Could not parse Master URL".
RUN python - <<'PY'
from pathlib import Path
import airflow.providers.apache.spark.hooks.spark_submit as module

path = Path(module.__file__)
source = path.read_text()

old = '''            if conn.port:
                conn_data["master"] = f"{conn.host}:{conn.port}"
            else:
                conn_data["master"] = conn.host
'''

new = '''            if conn.port:
                if conn.conn_type == "spark" and conn.host and "://" not in conn.host:
                    conn_data["master"] = f"spark://{conn.host}:{conn.port}"
                else:
                    conn_data["master"] = f"{conn.host}:{conn.port}"
            else:
                if conn.conn_type == "spark" and conn.host and "://" not in conn.host:
                    conn_data["master"] = f"spark://{conn.host}"
                else:
                    conn_data["master"] = conn.host
'''

if old not in source:
    raise RuntimeError(f"Expected Spark master code not found in {path}")

path.write_text(source.replace(old, new, 1))
print(f"Patched successfully: {path}")
PY
