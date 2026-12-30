from typing import Annotated

import fastapi

from op_laughs import dependencies, models, schemas, services
from op_laughs.db import s3

router = fastapi.APIRouter(prefix="/api/v1", tags=["catalog"])

# Postgres text cannot hold NUL
NO_NUL = r"^[^\x00]*$"


@router.get(
    "/characters",
    response_model=list[schemas.catalog.CharacterResponse],
)
def list_characters(
    session: dependencies.SessionDep,
    s3_service: dependencies.S3ServiceDep,
) -> list[schemas.catalog.CharacterResponse]:
    characters = services.catalog.list_characters(session)
    return [create_character_response(item, s3_service) for item in characters]


@router.get(
    "/characters/{slug}",
    response_model=schemas.catalog.CharacterResponse,
    responses={
        fastapi.status.HTTP_404_NOT_FOUND: {"model": schemas.core.ErrorResponse},
        fastapi.status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": schemas.core.ErrorResponse
        },
    },
)
def get_character(
    slug: Annotated[str, fastapi.Path(pattern=NO_NUL)],
    session: dependencies.SessionDep,
    s3_service: dependencies.S3ServiceDep,
) -> schemas.catalog.CharacterResponse:
    character = services.catalog.get_character(session, slug)
    if character is None:
        raise fastapi.HTTPException(
            status_code=fastapi.status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    return create_character_response(character, s3_service)


@router.get(
    "/laughs",
    response_model=list[schemas.catalog.LaughResponse],
    responses={
        fastapi.status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": schemas.core.ErrorResponse
        },
    },
)
def list_laughs(
    session: dependencies.SessionDep,
    s3_service: dependencies.S3ServiceDep,
    character: Annotated[
        str | None,
        fastapi.Query(pattern=NO_NUL, description="Only this character's laughs"),
    ] = None,
    q: Annotated[
        str,
        fastapi.Query(
            pattern=NO_NUL,
            max_length=100,
            description="Part of a laugh's spelling or of the character's name",
        ),
    ] = "",
) -> list[schemas.catalog.LaughResponse]:
    laughs = services.catalog.list_laughs(
        session, character_slug=character, query=q.strip()
    )
    return [create_laugh_response(laugh, s3_service) for laugh in laughs]


def create_character_response(
    character: models.catalog.Character, s3_service: s3.S3Service
) -> schemas.catalog.CharacterResponse:
    portrait_url = None
    if character.portrait_key is not None:
        portrait_url = s3_service.get_media_url(character.portrait_key)

    return schemas.catalog.CharacterResponse(
        slug=character.slug,
        name=character.name,
        epithet=character.epithet,
        portrait_url=portrait_url,
    )


def create_laugh_response(
    laugh: models.catalog.Laugh, s3_service: s3.S3Service
) -> schemas.catalog.LaughResponse:
    clips = [
        {
            "url": s3_service.get_media_url(clip.object_key),
            "content_type": clip.content_type,
            "duration_ms": clip.duration_ms,
            "source": clip.source,
            "source_number": clip.source_number,
            "timestamp_ms": clip.timestamp_ms,
        }
        for clip in laugh.clips
    ]

    return schemas.catalog.LaughResponse.model_validate(
        {
            "character": {
                "slug": laugh.character.slug,
                "name": laugh.character.name,
            },
            "romanized": laugh.romanized,
            "japanese": laugh.japanese,
            "notes": laugh.notes,
            "clips": clips,
        }
    )
