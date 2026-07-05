from abc import ABC, abstractmethod
from typing import Any


class BaseLLMClient(ABC):
    @abstractmethod
    def complete_json(
        self,
        instructions: str,
        input_text: str,
        max_output_tokens: int = 1000,
    ) -> dict[str, Any]:
        pass
