import json
import inspect
from typing import Any

from framework.brain.llm import BaseLLMClient
from framework.contracts.registry import ContractRegistry
from framework.routers.base import BaseBrainRouter
from framework.schemas.brain import BrainDecision
from framework.schemas.contract import Contract


class RegistryBrainRouter(BaseBrainRouter):
    def __init__(
        self,
        llm: BaseLLMClient,
        instructions: str,
        fallback_contract_tag: str,
        fallback_param_name: str,
        max_output_tokens: int = 700,
    ):
        self.llm = llm
        self.instructions = instructions
        self.fallback_contract_tag = fallback_contract_tag
        self.fallback_param_name = fallback_param_name
        self.max_output_tokens = max_output_tokens

    async def route(
        self,
        message: str,
        registry: ContractRegistry,
    ) -> BrainDecision:
        try:
            payload = self.llm.complete_json(
                instructions=self.instructions,
                input_text=self._build_input(
                    message=message,
                    registry=registry,
                ),
                max_output_tokens=self.max_output_tokens,
            )
            if inspect.isawaitable(payload):
                payload = await payload
        except Exception as error:
            return self._fallback_decision(
                message=message,
                reason=f"Brain LLM failed: {error.__class__.__name__}: {error}",
            )

        return self._parse_decision(
            payload=payload,
            message=message,
            registry=registry,
        )

    def _build_input(
        self,
        message: str,
        registry: ContractRegistry,
    ) -> str:
        return (
            f"Mensagem do usuario:\n{message}\n\n"
            f"Contracts disponiveis:\n{self._describe_contracts(registry)}"
        )

    def _describe_contracts(self, registry: ContractRegistry) -> str:
        blocks = [
            self._describe_contract(contract)
            for contract in registry.list()
        ]
        return "\n\n---\n\n".join(blocks)

    def _describe_contract(self, contract: Contract) -> str:
        schema = contract.input_schema.model_json_schema()
        schema_json = json.dumps(schema, ensure_ascii=False, indent=2)

        return "\n".join(
            [
                f"Contract: {contract.tag}",
                f"Descricao de roteamento: {contract.routing_description or contract.description}",
                "Input schema JSON:",
                schema_json,
            ]
        )

    def _parse_decision(
        self,
        payload: dict[str, Any],
        message: str,
        registry: ContractRegistry,
    ) -> BrainDecision:
        contract_tag = payload.get("contract_tag")

        if not isinstance(contract_tag, str) or not registry.exists(contract_tag):
            return self._fallback_decision(
                message=message,
                reason="Brain returned invalid contract_tag.",
            )

        raw_params = payload.get("raw_params", {})

        if not isinstance(raw_params, dict):
            raw_params = {}

        confidence = self._parse_confidence(payload.get("confidence", 0.5))

        reason = payload.get("reason")
        if reason is not None and not isinstance(reason, str):
            reason = str(reason)

        return BrainDecision(
            contract_tag=contract_tag,
            confidence=confidence,
            reason=reason,
            raw_params=raw_params,
        )

    def _fallback_decision(
        self,
        message: str,
        reason: str,
    ) -> BrainDecision:
        return BrainDecision(
            contract_tag=self.fallback_contract_tag,
            confidence=0.1,
            reason=reason,
            raw_params={
                self.fallback_param_name: message,
            },
        )

    def _parse_confidence(self, value: Any) -> float:
        try:
            confidence = float(value)
        except (TypeError, ValueError):
            confidence = 0.5

        return max(0.0, min(1.0, confidence))
