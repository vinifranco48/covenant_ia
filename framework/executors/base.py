from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from pydantic import BaseModel

from framework.schemas.result import ExecutionResult

if TYPE_CHECKING:
    from framework.core.context import ExecutionContext


class BaseExecutor(ABC):
    name: str
    description: str | None = None

    @abstractmethod
    async def execute(
        self,
        params: BaseModel,
        context: ExecutionContext,
    ) -> ExecutionResult:
        pass
