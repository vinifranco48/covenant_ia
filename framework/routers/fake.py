from typing import Any

from framework.contracts.registry import ContractRegistry
from framework.routers.base import BaseBrainRouter
from framework.schemas.brain import BrainDecision


class FakeBrainRouter(BaseBrainRouter):
    def __init__(
        self,
        contract_tag: str,
        confidence: float = 1.0,
        reason: str | None = "Fake router decision.",
        raw_params: dict[str, Any] | None = None,
    ):
        self.contract_tag = contract_tag
        self.confidence = confidence
        self.reason = reason
        self.raw_params = raw_params

    async def route(
        self,
        message: str,
        registry: ContractRegistry,
    ) -> BrainDecision:
        return BrainDecision(
            contract_tag=self.contract_tag,
            confidence=self.confidence,
            reason=self.reason,
            raw_params=self.raw_params,
        )
