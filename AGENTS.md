# OP Laughs

Website cataloging One Piece character laughs ("Shishishi", "Zehahaha", "Kuhahaha"): who laughs, how it's written, and audio clips with episode/chapter sources.

`backend/AGENTS.md` and `frontend/AGENTS.md` cover their subtrees; the closer file wins. `.omp/RULES.md` holds the hard rules.

## Status

Backend: skeleton with health checks, migrations setup, and no domain tables yet. Frontend: not started; `frontend/AGENTS.md` is the plan for it.

## Layout

```
├── Makefile              # the only entrypoint for dev commands
├── check.sh              # quality gate; every step is a make target
├── compose.yaml          # dev services: Postgres and S3
├── .env.example          # every env var with a dev default
├── infra/dev/            # dev-only service config and bucket creation
├── backend/              # FastAPI service
│   └── openapi.json      # generated API contract, committed
└── frontend/             # React SPA (planned)
```

## Stack

|Concern|Choice|
|---|---|
|Backend|Python 3.14, FastAPI, Pydantic, SQLAlchemy 2, Alembic, psycopg 3, boto3; uv|
|Backend checks|ruff, ty, pytest|
|Frontend|React, TypeScript (strict), Vite, TanStack Router + Query, pnpm|
|Database|PostgreSQL 18, same major version in dev and production|
|Object storage|S3 API only. Dev: SeaweedFS. Production: DigitalOcean Spaces|

The frontend is a pure SPA with no SSR: FastAPI is the only server.

## Commands

Needs Linux, uv (`mise.toml` pins it), GNU make, and Docker with the compose plugin. `make` prints every target.

- `make setup`: install dependencies
- `make dev`: start the services and run the API with reload on `localhost:8080`
- `./check.sh`: format, lint, types, API schema, tests without services. Under 25s, no Docker; you cannot finish a turn while it fails
- `./check.sh full`: adds the lockfile, all tests with the coverage floor, and the production image. Needs Docker
- `make test-fast args="-k health"`: run a subset
- `make migrate-new name=add_tags`, then `make migrate-up`

If a workflow needs a new command, add a make target. If it is a check, add it to `check.sh` too.

## Docker

- Docker runs Postgres and S3 in dev, and packages the API for production. The API, tests, linters, and codegen run on the host, so editors, agents, and `check.sh` share one environment.
- Pin image tags; never `latest`. Publish ports on `127.0.0.1` only.
- For a second checkout running at the same time, change the ports and URLs in its `.env`.

## Configuration

All runtime config comes from environment variables. Adding one means updating `Settings` and `.env.example` in the same change. The same image runs everywhere; only the environment differs.

## Architecture

- **API contract.** The Pydantic models and routes are the source. `make gen` writes `backend/openapi.json`; frontend types are generated from that file. Never hand-write request or response types in the frontend.
- **Media.** Audio and images go to object storage, never Postgres or the API's disk. The database stores object keys, not URLs. The browser uploads directly with presigned PUT URLs.
- **Domain model (initial).** `characters` (slug, name, epithet, portrait key) → `laughs` (romanized text, Japanese text, notes) → `clips` (object key, content type, duration, source: anime episode or manga chapter, timestamp).

## Deployment

- `make images` builds `backend/Dockerfile` for DigitalOcean Container Registry. Database: Managed PostgreSQL. Storage: Spaces.
- Migrations are a release step (`alembic upgrade head` in the API image), never run on server start.

## Ask before choosing

- Deploy runtime (App Platform or Droplet + compose), how `/api` is routed in production, CI/CD
- Styling approach or component library
- Auth for contributors and admins (the public catalog is read-only)

## Working rules

- Verify changes against the running app (hit the endpoint, load the page), not only through tests.
- Keep these files current when layout, commands, or conventions change.
