"""
FastAPI backend application initialization.
"""

import contextlib
from collections.abc import AsyncGenerator

import fastapi
from fastapi import exceptions, responses

from op_laughs import logging, routes, schemas
from op_laughs.db import postgres, s3


def create_app() -> fastapi.FastAPI:
    logging.configure_logging()
    app = fastapi.FastAPI(
        title="OP Laughs API",
        version="1",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )

    add_exception_handlers(app)
    add_routers(app)

    return app


# Actions before and after the application begins accepting requests.
# See: https://fastapi.tiangolo.com/advanced/events/#lifespan
@contextlib.asynccontextmanager
async def lifespan(_: fastapi.FastAPI) -> AsyncGenerator[None]:
    # Setup: create both clients here, because handlers run in several threads
    postgres_service = postgres.POSTGRES_SERVICE
    s3_service = s3.S3_SERVICE
    postgres_service.get_engine()
    s3_service.get_client()

    try:
        yield
    finally:
        # Teardown
        s3_service.close()
        postgres_service.close()


def add_exception_handlers(app: fastapi.FastAPI) -> None:
    """Give every error the ErrorResponse shape. HTTPException already has it."""

    @app.exception_handler(exceptions.RequestValidationError)
    def validation_exception_handler(
        _: fastapi.Request, exc: exceptions.RequestValidationError
    ) -> responses.JSONResponse:
        problems = [
            f"{'.'.join(map(str, error['loc']))}: {error['msg']}"
            for error in exc.errors()
        ]
        return create_error_response(
            fastapi.status.HTTP_422_UNPROCESSABLE_CONTENT, "; ".join(problems)
        )

    # Starlette still logs the traceback
    @app.exception_handler(Exception)
    def global_exception_handler(
        _: fastapi.Request, exc: Exception
    ) -> responses.JSONResponse:
        return create_error_response(
            fastapi.status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error"
        )


def create_error_response(status_code: int, detail: str) -> responses.JSONResponse:
    return responses.JSONResponse(
        status_code=status_code,
        content=schemas.core.ErrorResponse(detail=detail).model_dump(),
    )


def add_routers(app: fastapi.FastAPI) -> None:
    app.include_router(routes.api_router)
