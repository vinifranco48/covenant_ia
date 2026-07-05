from abc import ABC, abstractmethod
from typing import Optional

from framework.memory.models import EmbeddedMemory, RetrievedMemory


class BaseMemoryProvider(ABC):
    @abstractmethod
    async def setup(self) -> None:
        pass

    @abstractmethod
    async def insert_memories(
        self,
        memories: list[EmbeddedMemory],
    ) -> None:
        pass

    @abstractmethod
    async def search_memories(
        self,
        search_vector: list[float],
        user_id: int | str,
        categories: Optional[list[str]] = None,
        limit: int = 2,
        score_threshold: float | None = 0.1,
    ) -> list[RetrievedMemory]:
        pass

    @abstractmethod
    async def delete_user_records(
        self,
        user_id: int | str,
    ) -> None:
        pass

    @abstractmethod
    async def delete_records(
        self,
        point_ids: list[str],
    ) -> None:
        pass

    @abstractmethod
    async def fetch_all_user_records(
        self,
        user_id: int | str,
    ) -> list[RetrievedMemory]:
        pass

    @abstractmethod
    async def get_all_categories(
        self,
        user_id: int | str,
    ) -> list[str]:
        pass
