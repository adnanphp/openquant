# Deployment

## Prerequisites
- Docker + Compose v2, Python 3.12, Node 22
- Free API keys: Finnhub, FRED, Groq
- (optional) Terraform, Kind, kubectl

## Environment variables (.env)
- `POSTGRES_*`, `MINIO_*`, `REDIS_URL`, `PGVECTOR_*`
- `FINNHUB_API_KEY`, `FRED_API_KEY`, `GROQ_API_KEY`, `GROQ_MODEL`
- `JWT_SECRET`, `FRONTEND_ORIGIN`, `OTEL_EXPORTER_OTLP_ENDPOINT`

## Compose (dev)
```bash
docker compose up -d
make ingest && make lakehouse && make dbt-run
.venv/bin/uvicorn openquant.api.main:app --port 8000
cd src/frontend && npm run dev
Compose (prod overlay)
bash
make docker-build
make compose-prod-up
Kubernetes (Kind)
bash
make tf-apply
make k8s-load-images
make k8s-apply
kubectl -n openquant get pods,svc,ingress,hpa
Troubleshooting
port 8000 in use → lsof -ti:8000 | xargs kill -9

Postgres not ready → wait for healthcheck

MLflow file store → sqlite backend (sqlite:////opt/airflow/mlflow.db)

LightGBM libgomp → install libgomp1 in the image

Groq 404 model → GROQ_MODEL=openai/gpt-oss-120b
