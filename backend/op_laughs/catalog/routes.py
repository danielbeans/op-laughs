from typing import Annotated

from fastapi import APIRouter, Path, Query

from op_laughs.catalog import models, schemas, services
from op_laughs.deps import MediaUrl, SessionDep
from op_laughs.errors import Error

router = APIRouter(prefix="/api/v1", tags=["catalog"])

# Postgres text cannot hold NUL.
NO_NUL = r"^[^\x00]*$"
Slug = Annotated[str, Path(pattern=NO_NUL)]
SlugFilter = Annotated[
    str | None, Query(pattern=NO_NUL, description="Only this character's laughs")
]
Search = Annotated[
    str,
    Query(
        pattern=NO_NUL,
        max_length=100,
        description="Part of a laugh's spelling or of the character's name",
    ),
]


def character_out(
    character: models.Character, media_url: MediaUrl
) -> schemas.Character:
    key = character.portrait_key
    return schemas.Character(
        slug=character.slug,
        name=character.name,
        epithet=character.epithet,
        portrait_url=None if key is None else media_url(key),
    )


def laugh_out(laugh: models.Laugh, media_url: MediaUrl) -> schemas.Laugh:
    return schemas.Laugh.model_validate(
        {
            "character": {
                "slug": laugh.character.slug,
                "name": laugh.character.name,
            },
            "romanized": laugh.romanized,
            "japanese": laugh.japanese,
            "notes": laugh.notes,
            "clips": [
                {
                    "url": media_url(clip.object_key),
                    "content_type": clip.content_type,
                    "duration_ms": clip.duration_ms,
                    "source": clip.source,
                    "source_number": clip.source_number,
                    "timestamp_ms": clip.timestamp_ms,
                }
                for clip in laugh.clips
            ],
        }
    )


@router.get("/characters")
def list_characters(
    session: SessionDep, media_url: MediaUrl
) -> list[schemas.Character]:
    return [
        character_out(character, media_url)
        for character in services.list_characters(session)
    ]


@router.get(
    "/characters/{slug}", responses={404: {"model": Error}, 422: {"model": Error}}
)
def get_character(
    slug: Slug, session: SessionDep, media_url: MediaUrl
) -> schemas.Character:
    return character_out(services.get_character(session, slug), media_url)


@router.get("/laughs", responses={422: {"model": Error}})
def list_laughs(
    session: SessionDep,
    media_url: MediaUrl,
    character: SlugFilter = None,
    q: Search = "",
) -> list[schemas.Laugh]:
    laughs = services.list_laughs(session, character_slug=character, query=q.strip())
    return [laugh_out(laugh, media_url) for laugh in laughs]
