# Backend

FastAPI service. Repo-wide rules live in `../AGENTS.md`; run commands through the root Makefile.

## Layout

- `op_laughs/main.py`: `create_app()` factory, lifespan, exception handlers
- `op_laughs/config.py`: `settings`, read from the environment on import
- `op_laughs/dependencies.py`: route dependencies, named `…Dep`
- `op_laughs/db/`: one service class per external store (`postgres.py`, `s3.py`), each with a module-level instance that the lifespan opens and closes
- `op_laughs/routes/`: HTTP; `__init__.py` collects the routers
- `op_laughs/seed.py`: dev-only seed command, run by `make seed`
- `seed/`: JSON fixtures shared by the seed command and tests
- `op_laughs/schemas/`: Pydantic
- `op_laughs/models/`: SQLAlchemy
- `op_laughs/services/`: queries and rules
- `migrations/`: Alembic; config is in `pyproject.toml`
- `tests/`: pytest, mirroring `op_laughs/`

Each area has one file of the same name in `routes/`, `schemas/`, `models/`, and `services/`, such as `catalog.py`; shared pieces and health checks are in `core.py`. Export new files from the package's `__init__.py`: migrations only see tables exported from `models/`. Services never import FastAPI or `schemas`.

## HTTP

- API routes live under `/api/v1`; health checks are unversioned.
- Every route declares its response type. Run `make gen` after changing a route or schema.
- Use `def` handlers: SQLAlchemy and boto3 are used synchronously here, and either one would block the event loop inside `async def`.
- One JSON error shape, `schemas.core.ErrorResponse`. Services return `None` for a missing row; the route raises `fastapi.HTTPException`. Declare a route's error responses. Never return SQL or S3 error text; log it.

## Database

- SQLAlchemy 2 style: `Mapped[...]` models and `select()`. No SQL built from strings.
- One session per request; a multi-step write is one transaction.
- Read generated migrations before applying them. Each needs a working `downgrade()`.
- IDs are UUIDs generated in Postgres and stay internal. Slugs (`monkey-d-luffy`) are unique and used in URLs. Timestamps are `timestamptz` in UTC.

## Object storage

- Dev uses path-style addressing; Spaces uses virtual-host style (`S3_USE_PATH_STYLE=false`).
- `S3_ENDPOINT` must be reachable from the browser too, because the host is part of a presigned URL's signature.
- Upload flow: the API validates content type and size and returns a short-lived presigned PUT and object key → the browser PUTs → the client confirms → the API checks the object with `head_object`, then writes the `clips` row.
- Object keys: `clips/<laugh-id>/<clip-id>.<ext>`, `portraits/<character-id>.<ext>`. Never derived from user filenames.
- Allowed audio: `audio/mpeg`, `audio/ogg`, `audio/webm`, `audio/mp4`, with a configured maximum size.

## Seed

`make seed` upserts the fixtures in `backend/seed/` by slug and uploads generated tone/portrait media to the dev bucket. It is idempotent, excluded from the production image, and never runs on startup or in migrations.

## Tests

- Tests that need Postgres or S3 are marked `integration`: they run in `make test` and `./check.sh full`, not in the fast gate.
- Test database behavior against real Postgres and storage against SeaweedFS; don't mock them. Leave the dev data as you found it: roll back transactions, and use and clean up a test key prefix.
- Test routes through the `client` fixture: the real app on its own migrated, empty database. Add rows with the `session` fixture.
