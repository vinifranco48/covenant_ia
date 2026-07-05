from abc import ABC, abstractmethod


class BaseEmbeddingProvider(ABC):
    @abstractmethod
    async def generate_embeddings(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        pass
