.PHONY: help install lint format typecheck test test-unit test-integration clean

PY := .venv/bin/python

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
