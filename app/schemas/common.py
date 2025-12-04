"""Common Pydantic schemas."""

from math import ceil
from typing import Generic, List, Sequence, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="Page number (1-indexed)")
    size: int = Field(20, ge=1, le=100, description="Page size")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def from_results(cls, items: Sequence[T], total: int, params: PaginationParams) -> "PaginatedResponse[T]":
        pages = max(1, ceil(total / params.size))
        return cls(data=list(items), total=total, page=params.page, size=params.size, pages=pages)
