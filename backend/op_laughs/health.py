import logging
from typing import Literal

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from op_laughs import db

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    database: bool
    storage: bool


@router.get("/healthz")
def healthz() -> Health:
    """The process is up."""
    return Health()


@router.get("/readyz", responses={503: {"model": Readiness}})
def readyz(request: Request, response: Response) -> Readiness:
    """The database answers and the bucket is reachable."""
    state = request.app.state
    readiness = Readiness(database=True, storage=True)
    try:
        db.ping(state.engine)
    except SQLAlchemyError:
        logger.exception("readiness: database unavailable")
        readiness.database = False
    try:
        state.s3.head_bucket(Bucket=state.settings.s3_bucket)
    except BotoCoreError, ClientError:
        logger.exception("readiness: storage unavailable")
        readiness.storage = False
    if not (readiness.database and readiness.storage):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return readiness
