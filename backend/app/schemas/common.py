from __future__ import annotations

from datetime import datetime
from typing import Generic, TypeAlias, TypeVar

from pydantic import BaseModel, ConfigDict


T = TypeVar("T")
JSONObject: TypeAlias = dict[str, object]


class AppBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class WriteBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ListResponse(AppBaseModel, Generic[T]):
    items: list[T]
    total: int


class TrendPoint(AppBaseModel):
    timestamp: datetime
    value: float
