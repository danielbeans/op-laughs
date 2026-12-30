from alembic import context

from op_laughs import models
from op_laughs.db import postgres

if context.is_offline_mode():
    raise SystemExit("offline migrations are not supported")

postgres_service = postgres.PostgresService()
with postgres_service.get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=models.core.Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
postgres_service.close()
