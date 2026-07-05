from typing import Any
from pydantic import ValidationError

from framework.core.context import ExecutionContext
from framework.schemas.contract import Contract
from framework.schemas.result import ExecutionResult


class ContractRunner:
    async def run(
        self,
        contract: Contract,
        raw_params: dict[str, Any],
        context: ExecutionContext,
    ) -> ExecutionResult:
        try:
            validated_params = contract.input_schema.model_validate(raw_params)

        except ValidationError as error:
            return ExecutionResult(
                success=False,
                error="ValidationError",
                message="Invalid parameters for contract.",
                data={
                    "details": error.errors()
                }
            )

        try:
            return await contract.executor.execute(
                params=validated_params,
                context=context,
            )

        except Exception as error:
            return ExecutionResult(
                success=False,
                error=error.__class__.__name__,
                message=str(error),
            )
