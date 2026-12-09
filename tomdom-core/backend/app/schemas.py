from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

LeadStatus = Literal[
    "new", "reviewing", "go", "conditional", "no_go", "contacted", "won", "lost"
]


class LeadCreate(BaseModel):
    title: str = Field(min_length=3, max_length=250)
    description: str = Field(default="", max_length=12000)
    location: str = Field(min_length=2, max_length=250)
    distance_km: float = Field(ge=0, le=20)
    source_name: str = Field(min_length=2, max_length=200)
    source_url: HttpUrl
    deadline: date | None = None
    contact: str | None = Field(default=None, max_length=500)
    status: LeadStatus = "new"
    assessment: str = Field(default="", max_length=4000)

    @field_validator("source_url")
    @classmethod
    def normalize_url(cls, value: HttpUrl) -> HttpUrl:
        if value.scheme not in {"http", "https"}:
            raise ValueError("Source URL must use HTTP or HTTPS.")
        return value


class LeadUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=250)
    description: str | None = Field(default=None, max_length=12000)
    location: str | None = Field(default=None, min_length=2, max_length=250)
    distance_km: float | None = Field(default=None, ge=0, le=20)
    source_name: str | None = Field(default=None, min_length=2, max_length=200)
    deadline: date | None = None
    contact: str | None = Field(default=None, max_length=500)
    status: LeadStatus | None = None
    assessment: str | None = Field(default=None, max_length=4000)


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    location: str
    distance_km: float
    source_name: str
    source_url: str
    deadline: str | None
    contact: str | None
    status: LeadStatus
    assessment: str
    created_at: str
    updated_at: str
