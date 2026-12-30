from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, contains_eager, selectinload

from op_laughs.catalog.models import Character, Laugh
from op_laughs.errors import NotFoundError


def list_characters(session: Session) -> Sequence[Character]:
    return session.scalars(
        select(Character).order_by(Character.name, Character.slug)
    ).all()


def get_character(session: Session, slug: str) -> Character:
    character = session.scalar(select(Character).where(Character.slug == slug))
    if character is None:
        raise NotFoundError("Character not found")
    return character


def list_laughs(
    session: Session, *, character_slug: str | None, query: str
) -> Sequence[Laugh]:
    """Laughs whose spelling or character name contains the query."""
    statement = (
        select(Laugh)
        .join(Laugh.character)
        .options(contains_eager(Laugh.character), selectinload(Laugh.clips))
        .order_by(Character.name, Character.slug, Laugh.romanized)
    )
    if character_slug is not None:
        statement = statement.where(Character.slug == character_slug)
    if query:
        columns = (Laugh.romanized, Laugh.japanese, Character.name)
        statement = statement.where(
            or_(*(column.icontains(query, autoescape=True) for column in columns))
        )
    return session.scalars(statement).all()
