import alembic.config
import pytest
from alembic import command


@pytest.mark.integration
@pytest.mark.usefixtures("empty_database")
def test_migrations_match_models_and_reverse(
    alembic_config: alembic.config.Config,
) -> None:
    command.upgrade(alembic_config, "head")
    command.check(alembic_config)
    command.downgrade(alembic_config, "base")
