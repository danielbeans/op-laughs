from typing import Literal

from pydantic import BaseModel


class CharacterRef(BaseModel):
    slug: str
    name: str


class Character(CharacterRef):
    epithet: str | None
    portrait_url: str | None


class Clip(BaseModel):
    url: str
    content_type: str
    duration_ms: int
    source: Literal["episode", "chapter"]
    source_number: int
    timestamp_ms: int | None


class Laugh(BaseModel):
    character: CharacterRef
    romanized: str
    japanese: str | None
    notes: str | None
    clips: list[Clip]
