.PHONY: help install lint format typecheck test test-unit test-integration clean

PY := $(CURDIR)/.venv/bin/python

help:
	@echo "install           - create venv and install deps"
	@echo "lint              - ruff check"
	@echo "format            - ruff format"
	@echo "typecheck         - mypy src/openquant"
	@echo "test              - run all tests with coverage"
	@echo "test-unit         - run unit tests only"
	@echo "test-integration  - run integration tests only"

install:
	python3 -m venv .venv
	$(PY) -m pip install -U pip
	$(PY) -m pip install -e ".[dev]"

lint:
	$(PY) -m ruff check src tests

format:
	$(PY) -m ruff format src tests
	$(PY) -m ruff check --fix src tests

typecheck:
	$(PY) -m mypy src/openquant

test:
	$(PY) -m pytest

test-unit:
	$(PY) -m pytest tests/unit

test-integration:
	$(PY) -m pytest tests/integration

ingest:
	$(PY) scripts/ingest.py $(ARGS)

ingest-incremental:
	$(PY) scripts/ingest.py --incremental $(ARGS)

migrate:
	$(PY) -m alembic upgrade head

migrate-new:
	$(PY) -m alembic revision --autogenerate -m "$(MSG)"

migrate-history:
	$(PY) -m alembic history --verbose


compose-up:
	docker compose up -d

compose-down:
	docker compose down

compose-ps:
	docker compose ps

timescale-setup:
	docker exec -i openquant-pg psql -U openquant -d openquant < scripts/timescale_setup.sql

lakehouse:
	$(PY) scripts/run_lakehouse.py --step all

lakehouse-bronze:
	$(PY) scripts/run_lakehouse.py --step bronze

lakehouse-silver:
	$(PY) scripts/run_lakehouse.py --step silver

lakehouse-gold:
	$(PY) scripts/run_lakehouse.py --step gold


kafka-up:
	docker compose up -d kafka

kafka-topics:
	docker exec openquant-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list

kafka-produce:
	$(PY) src/openquant/streaming/producer.py $(N)

kafka-consume:
	$(PY) src/openquant/streaming/consumer.py $(N)

clean:
	rm -rf .mypy_cache .ruff_cache .pytest_cache .coverage htmlcov

# --- Phase 4: dbt ---
DBT := $(CURDIR)/.venv/bin/dbt

dbt-debug:
	$(DBT) debug --project-dir dbt --profiles-dir dbt

dbt-run:
	$(DBT) run --project-dir dbt --profiles-dir dbt

dbt-test:
	$(DBT) test --project-dir dbt --profiles-dir dbt

dbt-docs:
	$(DBT) docs generate --project-dir dbt --profiles-dir dbt
	$(DBT) docs serve --project-dir dbt --profiles-dir dbt --port 8082

# --- Phase 4: Superset ---
superset-up:
	docker compose up -d superset-db superset-redis superset

superset-init:
	docker exec openquant-superset superset db upgrade
	docker exec openquant-superset superset fab create-admin --username admin --firstname Admin --lastname User --email admin@openquant.local --password admin
	docker exec openquant-superset superset init

# --- Phase 4: Superset ---

# --- Phase 5: NLP ---
nlp-run:
	$(PY) -m openquant.nlp.pipeline $(N)

nlp-run-all:
	$(PY) -m openquant.nlp.pipeline

# --- Phase 6: ML ---
ml-features:
	$(PY) -m openquant.ml.features

ml-audit:
	$(PY) -m openquant.ml.leakage_audit

ml-baselines:
	$(PY) -m openquant.ml.baselines

# --- Phase 7: Backtest ---
backtest-run:
	$(PY) scripts/run_backtest.py $(ARGS)

backtest-optimize:
	$(PY) scripts/run_backtest.py --optimize $(ARGS)

# --- Phase 9: API ---
api-run:
	$(PY) -m uvicorn openquant.api.main:app --host 0.0.0.0 --port 8000 --reload

api-test:
	$(PY) -m pytest tests/api -v

# --- Phase 12: Infrastructure ---
docker-build-api:
	docker build -f docker/api/Dockerfile -t openquant-api:latest .

docker-build-frontend:
	docker build -f docker/frontend/Dockerfile -t openquant-frontend:latest ./src/frontend

docker-build: docker-build-api docker-build-frontend

compose-prod-up:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

compose-prod-down:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml down

tf-init:
	cd terraform && terraform init

tf-apply:
	cd terraform && terraform apply -auto-approve

tf-destroy:
	cd terraform && terraform destroy -auto-approve

k8s-load-images:
	kind load docker-image openquant-api:latest --name openquant
	kind load docker-image openquant-frontend:latest --name openquant

k8s-apply:
	kubectl apply -f k8s/

k8s-status:
	kubectl -n openquant get pods,svc,ingress,hpa

# --- Phase 13: Observability ---
obs-up:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml -f docker-compose.observability.yml up -d prometheus grafana loki promtail otel-collector

obs-down:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml -f docker-compose.observability.yml down

metrics:
	curl -s http://localhost:8000/metrics | head -40

prom-targets:
	curl -s http://localhost:9090/api/v1/targets | python3 -c "import sys,json; [print(t['labels']['job'], t['health']) for t in json.load(sys.stdin)['data']['activeTargets']]"
