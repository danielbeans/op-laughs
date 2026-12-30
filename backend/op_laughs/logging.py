"""Configure application logging and route stdlib and uvicorn logs through loguru."""

import inspect
import logging
import sys
from types import FrameType
from typing import TYPE_CHECKING

from loguru import logger

from op_laughs import config

if TYPE_CHECKING:
    from loguru import Record


class InterceptHandler(logging.Handler):
    """Send stdlib logging records to loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame: FrameType | None = inspect.currentframe()
        depth = 0
        while frame is not None and (
            depth == 0 or frame.f_code.co_filename == logging.__file__
        ):
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def _format_record(record: Record) -> str:
    template = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
    if record["extra"]:
        template += " | {extra}"
    return template + "\n"


def configure_logging() -> None:
    """Install the single loguru sink and intercept stdlib and uvicorn logging."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=config.settings.log_level.upper(),
        format=_format_record,
    )

    intercept = InterceptHandler()
    logging.basicConfig(handlers=[intercept], level=logging.NOTSET, force=True)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers = [intercept]
        uvicorn_logger.propagate = False
        uvicorn_logger.setLevel(logging.NOTSET)
