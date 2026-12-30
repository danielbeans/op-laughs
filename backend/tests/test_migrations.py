from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, make_url, text

from op_laughs.config import Settings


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


@pytest.mark.integration
@pytest.mark.usefixtures("empty_database")
def test_migrations_match_models_and_reverse():
    config = Config(toml_file=Path(__file__).parents[1] / "pyproject.toml")
    command.upgrade(config, "head")
    command.check(config)
    command.downgrade(config, "base")
