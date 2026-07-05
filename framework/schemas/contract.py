from typing import Type
from pydantic import BaseModel, ConfigDict

from framework.schemas.prompt import Prompt
from framework.executors.base import BaseExecutor


class Contract(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    tag: str
    description: str
    routing_description: str | None = None
    prompt: Prompt
    input_schema: Type[BaseModel]
    executor: BaseExecutor
    use_memory: bool = False
