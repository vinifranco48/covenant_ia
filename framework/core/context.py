from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from framework.tracing.collector import TraceCollector

if TYPE_CHECKING:
    from framework.schemas.contract import Contract
    from framework.schemas.prompt import Prompt


@dataclass
class ExecutionContext:
    contract: Contract
    message: str
    trace: TraceCollector
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def prompt(self) -> Prompt:
        return self.contract.prompt

    def record(self, name: str, data: dict[str, Any] | None = None) -> None:
        self.trace.record(name, data)
