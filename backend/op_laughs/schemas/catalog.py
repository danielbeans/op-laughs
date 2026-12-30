from typing import Literal

import pydantic

from op_laughs.schemas import core


class CharacterSummaryResponse(core.BaseResponse):
    slug: str = pydantic.Field(..., description="Unique name used in URLs")
    name: str = pydantic.Field(..., description="Character name")


class CharacterResponse(CharacterSummaryResponse):
    epithet: str | None = pydantic.Field(..., description="Character epithet")
    portrait_url: str | None = pydantic.Field(
        ..., description="Temporary URL of the portrait"
    )


class ClipResponse(core.BaseResponse):
    url: str = pydantic.Field(..., description="Temporary URL of the audio")
    content_type: str = pydantic.Field(..., description="Audio media type")
    duration_ms: int = pydantic.Field(..., description="Length in milliseconds")
    # Where the clip comes from
    source: Literal["episode", "chapter"] = pydantic.Field(
        ..., description="Anime episode or manga chapter"
    )
    source_number: int = pydantic.Field(..., description="Episode or chapter number")
    timestamp_ms: int | None = pydantic.Field(
        ..., description="Where the laugh starts in the episode, in milliseconds"
    )


class LaughResponse(core.BaseResponse):
    character: CharacterSummaryResponse = pydantic.Field(..., description="Who laughs")
    romanized: str = pydantic.Field(..., description="Spelling in Latin letters")
    japanese: str | None = pydantic.Field(..., description="Spelling in Japanese")
    notes: str | None = pydantic.Field(..., description="Notes about the laugh")
    clips: list[ClipResponse] = pydantic.Field(..., description="Recordings")
