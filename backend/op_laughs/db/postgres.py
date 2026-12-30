import sqlalchemy

from op_laughs import config


class PostgresService:
    """Service for connecting to PostgreSQL."""

    def __init__(self) -> None:
        self._engine: sqlalchemy.Engine | None = None

    def get_engine(self) -> sqlalchemy.Engine:
        if self._engine is None:
            self._engine = sqlalchemy.create_engine(
                config.settings.database_url.get_secret_value(),
                pool_pre_ping=True,
                connect_args={"connect_timeout": 3},
            )
        return self._engine

    def ping(self) -> None:
        with self.get_engine().connect() as connection:
            connection.execute(sqlalchemy.text("SELECT 1"))

    def close(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None


POSTGRES_SERVICE = PostgresService()


def get_postgres_service() -> PostgresService:
    return POSTGRES_SERVICE
