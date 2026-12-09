from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class MonitorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: HttpUrl
    check_interval: int = Field(default=300, ge=60)


class MonitorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: str
    check_interval: int
    is_active: bool
    created_at: datetime

class MonitorUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )

    url: HttpUrl | None = None

    check_interval: int | None = Field(
        default=None,
        ge=60,
    )

    is_active: bool | None = None
