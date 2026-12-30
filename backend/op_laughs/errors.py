"""The API's one error shape, and where errors become status codes."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class Error(BaseModel):
    """Body of every error response."""

    detail: str


class NotFoundError(Exception):
    """The requested thing does not exist. The message is shown to clients."""


def _response(status_code: int, detail: str) -> JSONResponse:
    return JSONResponse(Error(detail=detail).model_dump(), status_code)


def add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    def not_found(_: Request, error: NotFoundError) -> JSONResponse:
        return _response(404, str(error))

    @app.exception_handler(RequestValidationError)
    def invalid(_: Request, error: RequestValidationError) -> JSONResponse:
        problems = (
            f"{'.'.join(map(str, problem['loc']))}: {problem['msg']}"
            for problem in error.errors()
        )
        return _response(422, "; ".join(problems))

    # Starlette still logs the traceback.
    @app.exception_handler(Exception)
    def unexpected(_: Request, __: Exception) -> JSONResponse:
        return _response(500, "Internal server error")
