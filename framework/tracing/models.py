from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class TraceEvent(BaseModel):
    name: str
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Trace(BaseModel):
    events: list[TraceEvent] = Field(default_factory=list)

    def add(self, name: str, data: dict[str, Any] | None = None) -> None:
        self.events.append(
            TraceEvent(
                name=name,
                data=data or {},
            )
        )
