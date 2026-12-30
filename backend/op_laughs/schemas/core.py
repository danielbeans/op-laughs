from typing import Literal

import pydantic


class BaseSchema(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(populate_by_name=True, extra="ignore")


class BaseResponse(BaseSchema): ...


class ErrorResponse(BaseResponse):
    detail: str = pydantic.Field(..., description="What went wrong")


class HealthResponse(BaseResponse):
    status: Literal["ok"] = pydantic.Field(
        default="ok", description="Always ok while the process is up"
    )


class ReadinessResponse(BaseResponse):
    database: bool = pydantic.Field(..., description="Whether the database answers")
    storage: bool = pydantic.Field(..., description="Whether the bucket is reachable")
