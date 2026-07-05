from pydantic import BaseModel


class EmbeddedMemory(BaseModel):
    user_id: int | str
    memory_text: str
    categories: list[str]
    date: str
    embedding: list[float]


class RetrievedMemory(BaseModel):
    point_id: str
    user_id: int | str
    memory_text: str
    categories: list[str]
    date: str
    score: float


class MemoryWithIds(BaseModel):
    memory_id: int
    memory_text: str
    memory_categories: list[str]