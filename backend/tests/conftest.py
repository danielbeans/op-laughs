from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import Session

from op_laughs.config import Settings
from op_laughs.db import make_engine
from op_laughs.main import create_app


@pytest.fixture
def alembic_config() -> Config:
    return Config(toml_file=Path(__file__).parents[1] / "pyproject.toml")


@pytest.fixture
def empty_database(monkeypatch) -> Iterator[None]:
    """Point DATABASE_URL at a new database, dropped afterwards."""
    url = make_url(Settings().database_url.get_secret_value())
    name = f"test_{uuid4().hex}"
    admin = create_engine(url, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f"CREATE DATABASE {name}"))
        try:
            new_url = url.set(database=name).render_as_string(hide_password=False)
            monkeypatch.setenv("DATABASE_URL", new_url)
            yield
        finally:
            connection.execute(text(f"DROP DATABASE {name} WITH (FORCE)"))
    admin.dispose()


@pytest.fixture
def client(empty_database, alembic_config) -> Iterator[TestClient]:
    """The app on a migrated database without rows."""
    command.upgrade(alembic_config, "head")
    with TestClient(create_app()) as client:
        yield client


@pytest.fixture
def session(client) -> Iterator[Session]:
    """A session on the client's database. Commit to make rows visible to it."""
    engine = make_engine(Settings())
    with Session(engine) as session:
        yield session
    engine.dispose()
