from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from op_laughs import health
from op_laughs.catalog import routes as catalog
from op_laughs.config import Settings
from op_laughs.db import make_engine
from op_laughs.errors import add_error_handlers
from op_laughs.storage import make_s3_client


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the app. Config is read at startup, so exporting the schema needs none."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        app.state.settings = settings or Settings()
        app.state.engine = make_engine(app.state.settings)
        app.state.s3 = make_s3_client(app.state.settings)
        try:
            yield
        finally:
            app.state.s3.close()
            app.state.engine.dispose()

    app = FastAPI(
        title="OP Laughs API",
        version="1",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    add_error_handlers(app)
    app.include_router(health.router)
    app.include_router(catalog.router)
    return app
