from framework.contracts.registry import ContractRegistry
from framework.core.context import ExecutionContext
from framework.core.runner import ContractRunner
from framework.extractors.base import BaseParameterExtractor
from framework.routers.base import BaseBrainRouter
from framework.schemas.result import ExecutionResult
from framework.tracing.collector import TraceCollector


class Orchestrator:
    def __init__(
        self,
        registry: ContractRegistry,
        router: BaseBrainRouter,
        extractor: BaseParameterExtractor,
        runner: ContractRunner | None = None,
        trace_enabled: bool = False,
    ):
        self.registry = registry
        self.router = router
        self.extractor = extractor
        self.runner = runner or ContractRunner()
        self.trace_enabled = trace_enabled

    async def run(self, message: str) -> ExecutionResult:
        trace = TraceCollector()

        trace.record(
            "message.received",
            {
                "message": message,
            },
        )

        trace.record("router.started")

        decision = await self.router.route(
            message=message,
            registry=self.registry,
        )

        trace.record(
            "router.finished",
            {
                "contract_tag": decision.contract_tag,
                "confidence": decision.confidence,
                "reason": decision.reason,
            },
        )

        contract = self.registry.get(decision.contract_tag)

        if contract is None:
            result = ExecutionResult(
                success=False,
                error="ContractNotFound",
                message=f"Contract not found: {decision.contract_tag}",
            )

            if self.trace_enabled:
                result.trace = [event.model_dump() for event in trace.get_trace().events]

            return result

        trace.record(
            "contract.selected",
            {
                "tag": contract.tag,
                "description": contract.description,
            },
        )

        context = ExecutionContext(
            contract=contract,
            message=message,
            trace=trace,
        )

        if decision.raw_params is not None:
            raw_params = decision.raw_params
            trace.record(
                "params.selected",
                {
                    "source": "router",
                    "raw_params": raw_params,
                },
            )
        else:
            trace.record("extractor.started")

            raw_params = await self.extractor.extract(
                contract=contract,
                message=message,
            )

            trace.record(
                "extractor.finished",
                {
                    "raw_params": raw_params,
                },
            )

            trace.record(
                "params.selected",
                {
                    "source": "extractor",
                    "raw_params": raw_params,
                },
            )

        trace.record("runner.started")

        result = await self.runner.run(
            contract=contract,
            raw_params=raw_params,
            context=context,
        )

        trace.record(
            "runner.finished",
            {
                "success": result.success,
                "error": result.error,
            },
        )

        if self.trace_enabled:
            result.trace = [event.model_dump() for event in trace.get_trace().events]

        return result
