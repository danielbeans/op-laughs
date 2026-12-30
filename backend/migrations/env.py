from importlib import import_module

from alembic import context

from op_laughs.config import Settings
from op_laughs.db import Base, make_engine

# Importing a models module registers its tables on Base.metadata.
for area in ("catalog",):
    import_module(f"op_laughs.{area}.models")

if context.is_offline_mode():
    raise SystemExit("offline migrations are not supported")

engine = make_engine(Settings())
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
