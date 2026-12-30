from collections.abc import Iterator
from typing import Annotated

import fastapi
from sqlalchemy import orm

from op_laughs.db import postgres, s3

PostgresServiceDep = Annotated[
    postgres.PostgresService, fastapi.Depends(postgres.get_postgres_service)
]

S3ServiceDep = Annotated[s3.S3Service, fastapi.Depends(s3.get_s3_service)]


def get_session(postgres_service: PostgresServiceDep) -> Iterator[orm.Session]:
    with orm.Session(postgres_service.get_engine()) as session:
        yield session


SessionDep = Annotated[orm.Session, fastapi.Depends(get_session)]
