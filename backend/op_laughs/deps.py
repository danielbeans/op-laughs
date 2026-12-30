from collections.abc import Callable, Iterator
from functools import partial
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from op_laughs.storage import presign_get


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


def get_media_url(request: Request) -> Callable[[str], str]:
    state = request.app.state
    return partial(presign_get, state.s3, state.settings.s3_bucket)


SessionDep = Annotated[Session, Depends(get_session)]
# Turns an object key into a URL the browser can load.
MediaUrl = Annotated[Callable[[str], str], Depends(get_media_url)]
