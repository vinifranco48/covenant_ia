from abc import ABC, abstractmethod
from typing import Any

from framework.schemas.contract import Contract


class BaseParameterExtractor(ABC):
    @abstractmethod
    async def extract(
        self,
        contract: Contract,
        message: str,
    ) -> dict[str, Any]:
        pass
