from collections.abc import Sequence

import sqlalchemy
from sqlalchemy import orm

from op_laughs import models


def list_characters(session: orm.Session) -> Sequence[models.catalog.Character]:
    character = models.catalog.Character
    statement = sqlalchemy.select(character).order_by(character.name, character.slug)
    return session.scalars(statement).all()


def get_character(session: orm.Session, slug: str) -> models.catalog.Character | None:
    character = models.catalog.Character
    return session.scalar(sqlalchemy.select(character).where(character.slug == slug))


def list_laughs(
    session: orm.Session,
    character_slug: str | None = None,
    query: str = "",
) -> Sequence[models.catalog.Laugh]:
    """List laughs whose spelling or character name contains the query."""
    character = models.catalog.Character
    laugh = models.catalog.Laugh

    statement = (
        sqlalchemy.select(laugh)
        .join(laugh.character)
        .options(orm.contains_eager(laugh.character), orm.selectinload(laugh.clips))
        .order_by(character.name, character.slug, laugh.romanized)
    )

    if character_slug is not None:
        statement = statement.where(character.slug == character_slug)

    if query:
        columns = [laugh.romanized, laugh.japanese, character.name]
        matches = [column.icontains(query, autoescape=True) for column in columns]
        statement = statement.where(sqlalchemy.or_(*matches))

    return session.scalars(statement).all()
