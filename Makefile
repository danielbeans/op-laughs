# The only entrypoint for dev commands. Tools run on the host through uv; Docker runs services.
.DEFAULT_GOAL := help
.PHONY: help setup up down logs psql dev migrate-up migrate-down migrate-new gen gen-check \
	fmt fmt-check lint types test-fast test lock-check images reset

# Real environment variables win over .env.
export UV_ENV_FILE := $(CURDIR)/.env
export PYTHONPATH := $(CURDIR)/backend
UV := uv run --directory backend --locked --quiet

help: ## Show this help
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "%-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.env:
	cp .env.example .env

setup: .env ## Install backend dependencies
	uv sync --directory backend --locked

up: .env ## Start Postgres and S3, create the bucket
	docker compose up --detach --wait
	$(UV) python ../infra/dev/create_bucket.py

down: ## Stop the services, keep their data
	docker compose down

logs: ## Follow service logs [s=postgres]
	docker compose logs --follow $(s)

psql: ## Open psql in the dev database
	docker compose exec postgres psql -U op_laughs op_laughs

dev: up ## Run the API with reload
	$(UV) sh -c 'exec uvicorn --factory op_laughs.main:create_app --reload --reload-dir op_laughs --port "$$API_PORT"'

migrate-up: up ## Apply all migrations
	$(UV) alembic upgrade head

migrate-down: up ## Revert the last migration
	$(UV) alembic downgrade -1

migrate-new: up ## Generate a migration from the models: name=add_tags
	@test -n "$(name)" || { echo "usage: make migrate-new name=add_tags" >&2; exit 2; }
	$(UV) alembic revision --autogenerate -m "$(name)"
	$(MAKE) fmt

gen: .env ## Regenerate backend/openapi.json
	$(UV) python -m op_laughs.openapi > backend/openapi.json.tmp
	mv backend/openapi.json.tmp backend/openapi.json

gen-check: .env ## Fail if backend/openapi.json is stale
	$(UV) python -m op_laughs.openapi | diff -u backend/openapi.json -

fmt: .env ## Format and apply safe lint fixes
	$(UV) ruff check --config pyproject.toml --fix . ../infra
	$(UV) ruff format --config pyproject.toml . ../infra

fmt-check: .env ## Check formatting
	$(UV) ruff format --config pyproject.toml --check . ../infra

lint: .env ## Lint
	$(UV) ruff check --config pyproject.toml . ../infra

types: .env ## Type-check
	$(UV) ty check . ../infra

test-fast: .env ## Tests that need no services [args="-k health"]
	$(UV) pytest -q -m "not integration" $(args)

test: up ## All tests with the coverage floor
	$(UV) pytest -q --cov --cov-report=term

lock-check: ## Fail if uv.lock is stale
	uv lock --directory backend --check

images: ## Build the production image
	docker build --tag op-laughs-api backend

reset: ## DESTRUCTIVE: delete the dev database and bucket
	docker compose down --volumes
