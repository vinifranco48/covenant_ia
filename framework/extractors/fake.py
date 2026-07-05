from typing import Any

from framework.schemas.contract import Contract
from framework.extractors.base import BaseParameterExtractor


class FakeParameterExtractor(BaseParameterExtractor):
    def __init__(self, params: dict[str, Any]):
        self.params = params

    async def extract(
        self,
        contract: Contract,
        message: str,
    ) -> dict[str, Any]:
        return self.params