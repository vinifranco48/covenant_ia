from typing import Any

from pydantic import BaseModel, Field


class BrainDecision(BaseModel):
    contract_tag: str
    confidence: float = Field(ge=0, le=1)
    reason: str | None = None
    raw_params: dict[str, Any] | None = None
