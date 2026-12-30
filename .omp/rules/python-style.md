---
description: Daniel's Python style (imports, naming, service classes, routes, schemas, comments, tests). Read before writing or editing any Python file.
globs: ["**/*.py"]
---

# Python style

`backend/AGENTS.md` says where code goes; this says how it reads. Ruff owns formatting.

## Imports

Import modules, not the classes and functions inside them. The call site then shows where a name comes from.

```python
# Yes
import uuid

import fastapi
from fastapi import status, testclient
from sqlalchemy import orm

from op_laughs import config, schemas, services
from op_laughs.db import postgres

# No
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from op_laughs.db.postgres import PostgresService
```

- Import names directly only from `typing` and `collections.abc`.
- Read settings as `config.settings.s3_bucket`. Never `from op_laughs.config import settings`.
- Reach area files through their package: `schemas.catalog.LaughResponse`, `services.catalog.list_laughs(...)`.
- Export each area file from its package's `__init__.py`: `from . import catalog as catalog`. `routes/__init__.py` collects routers instead.

## Naming

- Functions start with a verb: `list_laughs`, `get_character`, `create_laugh_response`, `add_routers`. Exceptions: health checks are named after their path, exception handlers end in `_exception_handler`, and the lifespan is `lifespan`.
- Use full words: `postgres_service`, `character_slug`. `e` and `exc` are fine for exceptions.
- Schemas end in `Request` or `Response`, dependencies in `Dep`, store classes in `Service`.
- Shared instances and constants are `UPPER_CASE`: `POSTGRES_SERVICE`, `MEDIA_URL_SECONDS`. `settings`, `router`, `api_router`, and `logger` stay lowercase.

## Functions

- Type every parameter and return value, including `-> None` and tests. Write `str | None`, not `Optional[str]`.
- Prefer plain functions. Use a class for something that holds a connection or client.
- Return early instead of nesting.
- Give intermediate results a name instead of packing steps into one expression. Separate steps with a blank line.
- Pass keyword arguments when a call has several or their meaning isn't obvious.
- Put the main function first and its helpers below it.

## Service classes

One class per external store. It creates its client on first use, and the module exposes one instance and a getter:

```python
class PostgresService:
    """Service for connecting to PostgreSQL."""

    def __init__(self) -> None:
        self._engine: sqlalchemy.Engine | None = None

    def get_engine(self) -> sqlalchemy.Engine:
        if self._engine is None:
            self._engine = sqlalchemy.create_engine(...)
        return self._engine

    def close(self) -> None: ...


POSTGRES_SERVICE = PostgresService()


def get_postgres_service() -> PostgresService:
    return POSTGRES_SERVICE
```

## Routes

```python
@router.get(
    "/characters/{slug}",
    response_model=schemas.catalog.CharacterResponse,
)
def get_character(
    slug: str,
    session: dependencies.SessionDep,
) -> schemas.catalog.CharacterResponse:
    character = services.catalog.get_character(session, slug)
    if character is None:
        raise fastapi.HTTPException(
            status_code=fastapi.status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    ...
```

- Set both `response_model` and the return type.
- Use `fastapi.status` constants, never bare numbers.
- Take dependencies as `dependencies.…Dep` parameters.
- Log with `logger`, never `print`. `print` is for scripts.

## Schemas

Inherit from `core.BaseResponse`; add a `BaseRequest` beside it for the first request body. Describe every field:

```python
class CharacterSummaryResponse(core.BaseResponse):
    slug: str = pydantic.Field(..., description="Unique name used in URLs")
```

## Comments and docstrings

- Use a one-line docstring when the name doesn't say enough. Skip it when it would repeat the name.
- Short comments label steps or groups of fields: `# Setup`, `# S3 Settings`. Others explain why, not what.
- No period at the end of a one-line comment.
- Mark known gaps with `# TODO: ...`.

## Tests

- Test files mirror `op_laughs/`: `routes/catalog.py` is tested in `tests/routes/test_catalog.py`.
- Name tests `test_<function>`, plus `__<case>` for a variant: `test_get_character__unknown_slug`.
- Separate setup, action, and assertions with blank lines.
- Use `@pytest.mark.parametrize("query,expected", [...])` for cases that differ only in data.
- Name data fixtures `sample_…`.
- Compare status codes with `status.HTTP_200_OK`.
