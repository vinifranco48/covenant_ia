from typing import Any
from pydantic import BaseModel, Field


class ExecutionResult(BaseModel):
    success: bool
    data: dict[str, Any] = Field(default_factory=dict)
    message: str | None = None
    error: str | None = None
    source: str | None = None
    trace: list[dict[str, Any]] | None = None
