import botocore.exceptions
import fastapi
import sqlalchemy.exc
from loguru import logger

from op_laughs import dependencies, schemas

router = fastapi.APIRouter(tags=["health"])


@router.get("/healthz", response_model=schemas.core.HealthResponse)
def healthz() -> schemas.core.HealthResponse:
    """The process is up."""
    return schemas.core.HealthResponse()


@router.get(
    "/readyz",
    response_model=schemas.core.ReadinessResponse,
    responses={
        fastapi.status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": schemas.core.ReadinessResponse
        }
    },
)
def readyz(
    response: fastapi.Response,
    postgres_service: dependencies.PostgresServiceDep,
    s3_service: dependencies.S3ServiceDep,
) -> schemas.core.ReadinessResponse:
    """The database answers and the bucket is reachable."""
    readiness = schemas.core.ReadinessResponse(database=True, storage=True)

    try:
        postgres_service.ping()
    except sqlalchemy.exc.SQLAlchemyError:
        logger.bind(dependency="database").error("readiness: database unavailable")
        readiness.database = False

    try:
        s3_service.ping()
    except botocore.exceptions.BotoCoreError, botocore.exceptions.ClientError:
        logger.bind(dependency="storage").error("readiness: storage unavailable")
        readiness.storage = False

    if not (readiness.database and readiness.storage):
        response.status_code = fastapi.status.HTTP_503_SERVICE_UNAVAILABLE
    return readiness
