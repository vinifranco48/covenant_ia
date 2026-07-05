from framework.schemas.contract import Contract


class ContractRegistry:
    def __init__(self):
        self._contracts: dict[str, Contract] = {}

    def register(self, contract: Contract) -> None:
        if contract.tag in self._contracts:
            raise ValueError(f"Contract already registered: {contract.tag}")

        self._contracts[contract.tag] = contract

    def get(self, tag: str) -> Contract | None:
        return self._contracts.get(tag)

    def list(self) -> list[Contract]:
        return list(self._contracts.values())

    def exists(self, tag: str) -> bool:
        return tag in self._contracts
