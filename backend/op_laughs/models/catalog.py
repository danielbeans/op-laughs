import uuid

import sqlalchemy
from sqlalchemy import orm

from op_laughs.models import core

NEW_ID = sqlalchemy.text("uuidv7()")


class Character(core.Base):
    __tablename__ = "characters"

    id: orm.Mapped[uuid.UUID] = orm.mapped_column(
        primary_key=True, server_default=NEW_ID
    )
    slug: orm.Mapped[str] = orm.mapped_column(unique=True)
    name: orm.Mapped[str]
    epithet: orm.Mapped[str | None]
    portrait_key: orm.Mapped[str | None]


class Laugh(core.Base):
    __tablename__ = "laughs"
    __table_args__ = (sqlalchemy.UniqueConstraint("character_id", "romanized"),)

    id: orm.Mapped[uuid.UUID] = orm.mapped_column(
        primary_key=True, server_default=NEW_ID
    )
    character_id: orm.Mapped[uuid.UUID] = orm.mapped_column(
        sqlalchemy.ForeignKey("characters.id", ondelete="CASCADE")
    )
    romanized: orm.Mapped[str]
    japanese: orm.Mapped[str | None]
    notes: orm.Mapped[str | None]

    # Relationships
    character: orm.Mapped[Character] = orm.relationship()
    clips: orm.Mapped[list[Clip]] = orm.relationship(order_by="Clip.id")


class Clip(core.Base):
    __tablename__ = "clips"
    __table_args__ = (
        sqlalchemy.CheckConstraint("duration_ms > 0", name="duration_positive"),
        sqlalchemy.CheckConstraint(
            "source IN ('episode', 'chapter')", name="source_known"
        ),
        sqlalchemy.CheckConstraint("source_number > 0", name="source_number_positive"),
        sqlalchemy.CheckConstraint("timestamp_ms >= 0", name="timestamp_not_negative"),
    )

    id: orm.Mapped[uuid.UUID] = orm.mapped_column(
        primary_key=True, server_default=NEW_ID
    )
    laugh_id: orm.Mapped[uuid.UUID] = orm.mapped_column(
        sqlalchemy.ForeignKey("laughs.id", ondelete="CASCADE"), index=True
    )
    object_key: orm.Mapped[str] = orm.mapped_column(unique=True)
    content_type: orm.Mapped[str]
    duration_ms: orm.Mapped[int]
    # Anime episode or manga chapter, and where in the episode the laugh starts
    source: orm.Mapped[str]
    source_number: orm.Mapped[int]
    timestamp_ms: orm.Mapped[int | None]
