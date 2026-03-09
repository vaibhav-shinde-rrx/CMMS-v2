"""Structured error response and dependency-details shape per FR-021."""

from typing import Optional

from pydantic import BaseModel, Field


class DependencyDetails(BaseModel):
    """Details for 400 when deactivation is blocked by dependencies. Per spec clarification."""

    activeUserCount: Optional[int] = Field(None, ge=0)
    activeGroupCount: Optional[int] = Field(None, ge=0)
    activeRoleCount: Optional[int] = Field(None, ge=0)


class ErrorDetail(BaseModel):
    """Structured error body: errorCode, message, optional details."""

    errorCode: str = Field(..., description="Machine-readable code")
    message: str = Field(..., description="Human-readable message")
    details: Optional[DependencyDetails] = Field(None, description="For 400 dependency-blocked deactivation")
