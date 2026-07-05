from abc import ABC, abstractmethod

from framework.contracts.registry import ContractRegistry
from framework.schemas.brain import BrainDecision


class BaseBrainRouter(ABC):
    @abstractmethod
    async def route(
        self,
        message: str,
        registry: ContractRegistry,
    ) -> BrainDecision:
        pass
