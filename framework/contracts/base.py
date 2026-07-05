from typing import Type
from pydantic import BaseModel

from framework.schemas.prompt import Prompt
from framework.schemas.contract import Contract
from framework.executors.base import BaseExecutor

def create_contract(
    tag: str,
    description: str,
    prompt: Prompt,
    input_schema: Type[BaseModel],
    executor: BaseExecutor,
    routing_description: str | None = None,
    use_memory: bool = False,
) -> Contract:
    return Contract(
        tag=tag,
        description=description,
        routing_description=routing_description or description,
        prompt=prompt,
        input_schema=input_schema,
        executor=executor,
        use_memory=use_memory,
    )
