import pathlib
import uuid
from collections.abc import Iterator

import alembic.config
import pydantic
import pytest
import sqlalchemy
from alembic import command
from fastapi import testclient
from sqlalchemy import orm

from op_laughs import config, main
from op_laughs.db import postgres


@pytest.fixture
def alembic_config() -> alembic.config.Config:
    pyproject = pathlib.Path(__file__).parents[1] / "pyproject.toml"
    return alembic.config.Config(toml_file=pyproject)


@pytest.fixture
def empty_database(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Point the settings at a new database, dropped afterwards."""
    url = sqlalchemy.make_url(config.settings.database_url.get_secret_value())
    name = f"test_{uuid.uuid4().hex}"
    admin = sqlalchemy.create_engine(url, isolation_level="AUTOCOMMIT")

    with admin.connect() as connection:
        connection.execute(sqlalchemy.text(f"CREATE DATABASE {name}"))
        try:
            new_url = url.set(database=name).render_as_string(hide_password=False)
            monkeypatch.setattr(
                config.settings, "database_url", pydantic.SecretStr(new_url)
            )
            yield
        finally:
            connection.execute(sqlalchemy.text(f"DROP DATABASE {name} WITH (FORCE)"))
    admin.dispose()


@pytest.fixture
def client(
    empty_database: None, alembic_config: alembic.config.Config
) -> Iterator[testclient.TestClient]:
    """The app on a migrated database without rows."""
    command.upgrade(alembic_config, "head")
    with testclient.TestClient(main.create_app()) as client:
        yield client


@pytest.fixture
def session(client: testclient.TestClient) -> Iterator[orm.Session]:
    """A session on the client's database. Commit to make rows visible to it."""
    with orm.Session(postgres.POSTGRES_SERVICE.get_engine()) as session:
        yield session
