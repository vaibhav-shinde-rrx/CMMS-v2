"""Shared pagination response schema. All list endpoints return totalCount, pageNumber, pageSize, totalPages."""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response per FR-020. Clients can compute totalPages from totalCount and pageSize."""

    items: list[T] = Field(..., description="Page of items")
    totalCount: int = Field(..., ge=0, description="Total number of items matching the filter")
    pageNumber: int = Field(..., ge=1, description="1-based page index")
    pageSize: int = Field(..., ge=1, le=100, description="Page size (max 100 per FRD)")
    totalPages: int = Field(..., ge=0, description="Total number of pages")
