# Backend

FastAPI service. Repo-wide rules live in `../AGENTS.md`; run commands through the root Makefile.

## Layout

- `op_laughs/main.py`: `create_app()` factory; the lifespan builds the engine and S3 client onto `app.state`
- `op_laughs/config.py`: `Settings`, read from the environment at startup
- `op_laughs/db.py`: SQLAlchemy `Base` and engine
- `op_laughs/storage.py`: S3 client
- `op_laughs/deps.py`: route dependencies: `SessionDep`, and `MediaUrl` to turn an object key into a presigned URL
- `op_laughs/errors.py`: the error shape, domain errors, and their status codes
- `op_laughs/health.py`: `/healthz` (process up), `/readyz` (database and bucket reachable)
- `op_laughs/catalog/`: characters, laughs, clips
- `migrations/`: Alembic; config is in `pyproject.toml`
- `tests/`: pytest

Add each area as a package, `op_laughs/<area>/`: `routes.py` (HTTP), `schemas.py` (Pydantic), `models.py` (SQLAlchemy), `services.py` (queries and rules). Services never import FastAPI or `schemas.py`. List every area in `migrations/env.py`, or autogenerate won't see its tables.

## HTTP

- API routes live under `/api/v1`; health checks are unversioned.
- Every route declares its response type. Run `make gen` after changing a route or schema.
- Use `def` handlers: SQLAlchemy and boto3 are used synchronously here, and either one would block the event loop inside `async def`.
- One JSON error shape, `Error`. Services raise domain errors; `errors.py` maps them to status codes. Declare a route's error responses with it. Never return SQL or S3 error text; log it.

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

## Tests

- Tests that need Postgres or S3 are marked `integration`: they run in `make test` and `./check.sh full`, not in the fast gate.
- Test database behavior against real Postgres and storage against SeaweedFS; don't mock them. Leave the dev data as you found it: roll back transactions, and use and clean up a test key prefix.
- Test routes through the `client` fixture: the real app on its own migrated, empty database. Add rows with the `session` fixture.
