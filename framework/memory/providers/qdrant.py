from typing import Optional
from uuid import uuid4

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchAny,
    MatchValue,
    PayloadSchemaType,
    PointIdsList,
    PointStruct,
    VectorParams,
)

from framework.memory.models import EmbeddedMemory, RetrievedMemory
from framework.memory.provider import BaseMemoryProvider


DISTANCE_MAP = {
    "dot": Distance.DOT,
    "cosine": Distance.COSINE,
    "euclid": Distance.EUCLID,
}


class QdrantMemoryProvider(BaseMemoryProvider):
    def __init__(
        self,
        url: str = "http://localhost:6333",
        collection_name: str = "memories",
        vector_size: int = 64,
        distance: str = "dot",
        api_key: str | None = None,
        payload_text_field: str = "memory_text",
        payload_user_id_field: str = "user_id",
        payload_categories_field: str = "categories",
        payload_date_field: str = "date",
        check_compatibility: bool = False,
    ):
        if distance not in DISTANCE_MAP:
            raise ValueError(
                f"Invalid distance '{distance}'. "
                f"Available options: {list(DISTANCE_MAP.keys())}"
            )

        self.collection_name = collection_name
        self.vector_size = vector_size
        self.distance = distance

        self.payload_text_field = payload_text_field
        self.payload_user_id_field = payload_user_id_field
        self.payload_categories_field = payload_categories_field
        self.payload_date_field = payload_date_field

        self.client = AsyncQdrantClient(
            url=url,
            api_key=api_key,
            check_compatibility=check_compatibility,
        )

    async def setup(self) -> None:
        collection_exists = await self.client.collection_exists(
            collection_name=self.collection_name,
        )

        if not collection_exists:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=DISTANCE_MAP[self.distance],
                ),
            )

        await self._ensure_payload_indexes()

    async def _ensure_payload_indexes(self) -> None:
        await self._create_payload_index(
            field_name=self.payload_user_id_field,
            field_schema=PayloadSchemaType.KEYWORD,
        )

        if self.payload_categories_field:
            await self._create_payload_index(
                field_name=self.payload_categories_field,
                field_schema=PayloadSchemaType.KEYWORD,
            )

    async def _create_payload_index(
        self,
        field_name: str,
        field_schema: PayloadSchemaType,
    ) -> None:
        try:
            await self.client.create_payload_index(
                collection_name=self.collection_name,
                field_name=field_name,
                field_schema=field_schema,
            )
        except Exception:
            pass

    async def insert_memories(
        self,
        memories: list[EmbeddedMemory],
    ) -> None:
        if not memories:
            return

        points = []

        for memory in memories:
            payload = {
                self.payload_user_id_field: str(memory.user_id),
                self.payload_text_field: memory.memory_text,
                self.payload_date_field: memory.date,
            }

            if self.payload_categories_field:
                if self.payload_categories_field == "categoria":
                    payload[self.payload_categories_field] = (
                        memory.categories[0] if memory.categories else None
                    )
                    payload["categories"] = memory.categories
                else:
                    payload[self.payload_categories_field] = memory.categories

            points.append(
                PointStruct(
                    id=uuid4().hex,
                    vector=memory.embedding,
                    payload=payload,
                )
            )

        await self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

    async def search_memories(
        self,
        search_vector: list[float],
        user_id: int | str,
        categories: Optional[list[str]] = None,
        limit: int = 2,
        score_threshold: float | None = 0.1,
    ) -> list[RetrievedMemory]:
        query_filter = self._build_filter(
            user_id=user_id,
            categories=categories,
        )

        result = await self.client.query_points(
            collection_name=self.collection_name,
            query=search_vector,
            with_payload=True,
            query_filter=query_filter,
            score_threshold=score_threshold,
            limit=limit,
        )

        return [
            self._convert_retrieved_record(point)
            for point in result.points
            if point is not None
        ]

    async def delete_user_records(
        self,
        user_id: int | str,
    ) -> None:
        await self.client.delete(
            collection_name=self.collection_name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key=self.payload_user_id_field,
                            match=MatchValue(value=str(user_id)),
                        )
                    ]
                )
            ),
        )

    async def delete_records(
        self,
        point_ids: list[str],
    ) -> None:
        if not point_ids:
            return

        await self.client.delete(
            collection_name=self.collection_name,
            points_selector=PointIdsList(
                points=point_ids,
            ),
        )

    async def fetch_all_user_records(
        self,
        user_id: int | str,
    ) -> list[RetrievedMemory]:
        points, _ = await self.client.scroll(
            collection_name=self.collection_name,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key=self.payload_user_id_field,
                        match=MatchValue(value=str(user_id)),
                    )
                ]
            ),
            with_payload=True,
            with_vectors=False,
            limit=10_000,
        )

        return [
            self._convert_retrieved_record(point)
            for point in points
            if point is not None
        ]

    async def get_all_categories(
        self,
        user_id: int | str,
    ) -> list[str]:
        if not self.payload_categories_field:
            return []

        facet_filter = Filter(
            must=[
                FieldCondition(
                    key=self.payload_user_id_field,
                    match=MatchValue(value=str(user_id)),
                )
            ]
        )

        try:
            facet_result = await self.client.facet(
                collection_name=self.collection_name,
                key=self.payload_categories_field,
                facet_filter=facet_filter,
                limit=1000,
            )

            return [
                str(hit.value)
                for hit in facet_result.hits
                if hit.value is not None
            ]

        except Exception:
            return []

    def _build_filter(
        self,
        user_id: int | str,
        categories: Optional[list[str]] = None,
    ) -> Filter:
        must_conditions = [
            FieldCondition(
                key=self.payload_user_id_field,
                match=MatchValue(value=str(user_id)),
            )
        ]

        if categories and self.payload_categories_field:
            must_conditions.append(
                FieldCondition(
                    key=self.payload_categories_field,
                    match=MatchAny(any=categories),
                )
            )

        return Filter(
            must=must_conditions,
        )

    def _convert_retrieved_record(self, point) -> RetrievedMemory:
        payload = point.payload or {}

        categories = self._extract_categories(payload)

        return RetrievedMemory(
            point_id=str(point.id),
            user_id=payload.get(self.payload_user_id_field),
            memory_text=payload.get(self.payload_text_field, ""),
            categories=categories,
            date=payload.get(self.payload_date_field, ""),
            score=getattr(point, "score", 0.0) or 0.0,
        )

    def _extract_categories(
        self,
        payload: dict,
    ) -> list[str]:
        if self.payload_categories_field:
            value = payload.get(self.payload_categories_field)

            if isinstance(value, list):
                return [str(item) for item in value]

            if isinstance(value, str):
                return [value]

        fallback_categories = payload.get("categories")

        if isinstance(fallback_categories, list):
            return [str(item) for item in fallback_categories]

        categoria = payload.get("categoria")

        if isinstance(categoria, str):
            return [categoria]

        return []