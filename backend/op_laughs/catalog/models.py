from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from op_laughs.db import Base

NEW_ID = text("uuidv7()")


class Character(Base):
    __tablename__ = "characters"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=NEW_ID)
    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    epithet: Mapped[str | None]
    portrait_key: Mapped[str | None]


class Laugh(Base):
    __tablename__ = "laughs"
    __table_args__ = (UniqueConstraint("character_id", "romanized"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=NEW_ID)
    character_id: Mapped[UUID] = mapped_column(
        ForeignKey("characters.id", ondelete="CASCADE")
    )
    romanized: Mapped[str]
    japanese: Mapped[str | None]
    notes: Mapped[str | None]

    character: Mapped[Character] = relationship()
    clips: Mapped[list[Clip]] = relationship(order_by="Clip.id")


class Clip(Base):
    __tablename__ = "clips"
    __table_args__ = (
        CheckConstraint("duration_ms > 0", name="duration_positive"),
        CheckConstraint("source IN ('episode', 'chapter')", name="source_known"),
        CheckConstraint("source_number > 0", name="source_number_positive"),
        CheckConstraint("timestamp_ms >= 0", name="timestamp_not_negative"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=NEW_ID)
    laugh_id: Mapped[UUID] = mapped_column(
        ForeignKey("laughs.id", ondelete="CASCADE"), index=True
    )
    object_key: Mapped[str] = mapped_column(unique=True)
    content_type: Mapped[str]
    duration_ms: Mapped[int]
    # Anime episode or manga chapter, and where in the episode the laugh starts.
    source: Mapped[str]
    source_number: Mapped[int]
    timestamp_ms: Mapped[int | None]
