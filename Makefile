# The only entrypoint for dev commands. Tools run on the host; Docker runs services.
.DEFAULT_GOAL := help
.PHONY: help setup up down logs psql dev dev-api dev-web migrate-up migrate-down migrate-new \
	gen gen-check fmt fmt-check lint types test-api test-web test-fast test lock-check \
	build-web images reset seed

# Real environment variables win over .env.
export UV_ENV_FILE := $(CURDIR)/.env
export PYTHONPATH := $(CURDIR)/backend
UV := uv run --directory backend --locked --quiet
PNPM := pnpm --dir frontend
WEB_DEPS := frontend/node_modules/.modules.yaml
ROUTE_TREE := frontend/src/routeTree.gen.ts

help: ## Show this help
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "%-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.env:
	cp .env.example .env

# Reinstalls when the lockfile changes, so a fresh checkout needs no extra step.
$(WEB_DEPS): frontend/package.json frontend/pnpm-lock.yaml
	$(PNPM) install --frozen-lockfile
	touch $@

setup: .env $(WEB_DEPS) ## Install dependencies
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

dev: migrate-up $(WEB_DEPS) ## Run the API and the frontend with reload
	$(MAKE) --jobs=2 dev-api dev-web

dev-api: up ## Run only the API
	$(UV) sh -c 'exec uvicorn --factory op_laughs.main:create_app --reload --reload-dir op_laughs --port "$$API_PORT"'

dev-web: .env $(WEB_DEPS) ## Run only the frontend
	$(PNPM) exec vite

migrate-up: up ## Apply all migrations
	$(UV) alembic upgrade head

seed: migrate-up ## Upsert the dev catalog and upload its media
	$(UV) python -m op_laughs.seed

migrate-down: up ## Revert the last migration
	$(UV) alembic downgrade -1

migrate-new: up ## Generate a migration from the models: name=add_tags
	@test -n "$(name)" || { echo "usage: make migrate-new name=add_tags" >&2; exit 2; }
	$(UV) alembic revision --autogenerate -m "$(name)"
	$(MAKE) fmt

gen: .env $(WEB_DEPS) ## Regenerate the API schema, frontend types, and route tree
	$(UV) python -m op_laughs.openapi > backend/openapi.json.tmp
	mv backend/openapi.json.tmp backend/openapi.json
	$(PNPM) exec openapi-typescript ../backend/openapi.json --output src/api/schema.gen.ts
	$(PNPM) exec tsr generate

gen-check: .env $(WEB_DEPS) ## Fail if a generated file is stale
	$(UV) python -m op_laughs.openapi | diff -u backend/openapi.json -
	$(PNPM) exec openapi-typescript ../backend/openapi.json --output src/api/schema.gen.ts --check
	@old=$$(mktemp) && trap 'rm "$$old"' EXIT && cp $(ROUTE_TREE) "$$old" && $(PNPM) exec tsr generate \
		&& { diff -u "$$old" $(ROUTE_TREE) || { cp "$$old" $(ROUTE_TREE); exit 1; }; }

fmt: .env $(WEB_DEPS) ## Format and apply safe lint fixes
	$(UV) ruff format --config pyproject.toml . ../infra
	$(UV) ruff check --config pyproject.toml --fix . ../infra
	$(PNPM) exec eslint --fix .
	$(PNPM) exec prettier --write --log-level warn .

fmt-check: .env $(WEB_DEPS) ## Check formatting
	$(UV) ruff format --config pyproject.toml --check . ../infra
	$(PNPM) exec prettier --check .

lint: .env $(WEB_DEPS) ## Lint
	$(UV) ruff check --config pyproject.toml . ../infra
	$(PNPM) exec eslint --max-warnings 0 .

types: .env $(WEB_DEPS) ## Type-check
	$(UV) ty check . ../infra
	$(PNPM) exec tsc --build

test-fast: test-api test-web ## Tests that need no services

test-web: .env $(WEB_DEPS) ## Frontend tests [args="-t search"]
	$(PNPM) exec vitest run $(args)

test-api: .env ## API tests that need no services [args="-k health"]
	$(UV) pytest -q -m "not integration" $(args)

test: up test-web ## All tests, with the API's coverage floor
	$(UV) pytest -q --cov --cov-report=term

lock-check: ## Fail if a lockfile is stale
	uv lock --directory backend --check
	$(PNPM) install --frozen-lockfile --lockfile-only

build-web: $(WEB_DEPS) ## Build the frontend into frontend/dist
	$(PNPM) exec vite build

images: ## Build the production image
	docker build --tag op-laughs-api backend

reset: ## DESTRUCTIVE: delete the dev database and bucket
	docker compose down --volumes
