from datetime import datetime

import dspy

from framework.memory.embeddings import BaseEmbeddingProvider
from framework.memory.models import EmbeddedMemory, MemoryWithIds, RetrievedMemory
from framework.memory.provider import BaseMemoryProvider


dspy.configure_cache(
    enable_disk_cache=False,
    enable_memory_cache=False,
)


class UpdateMemorySignature(dspy.Signature):
    """
    You will be given the conversation between user and assistant and some similar memories from the database.
    Your goal is to decide how to combine the new memories into the database with the existing memories.

    Actions meaning:
    - ADD: add new memories into the database as a new memory
    - UPDATE: update an existing memory with richer information.
    - DELETE: remove memory items from the database that aren't required anymore due to new information
    - NOOP: No need to take any action.

    If no action is required you can finish.

    Think less and do actions.
    """

    messages: list[dict] = dspy.InputField(
        description="List of messages used to decide which memory action should be taken."
    )

    existing_memories: list[MemoryWithIds] = dspy.InputField(
        description="Existing similar memories retrieved from the vector database."
    )

    summary: str = dspy.OutputField(
        description="Summarize what you did. Very short, less than 10 words."
    )


class MemoryUpdater:
    def __init__(
        self,
        provider: BaseMemoryProvider,
        embedding_provider: BaseEmbeddingProvider,
        lm: dspy.LM,
        search_limit: int = 2,
        score_threshold: float | None = 0.1,
        max_iters: int = 3,
    ):
        self.provider = provider
        self.embedding_provider = embedding_provider
        self.lm = lm
        self.search_limit = search_limit
        self.score_threshold = score_threshold
        self.max_iters = max_iters

    async def update_memories(
        self,
        user_id: int | str,
        messages: list[dict],
    ) -> str:
        latest_user_message = self._get_latest_user_message(messages)

        embedding = (
            await self.embedding_provider.generate_embeddings(
                [latest_user_message]
            )
        )[0]

        retrieved_memories = await self.provider.search_memories(
            search_vector=embedding,
            user_id=user_id,
            limit=self.search_limit,
            score_threshold=self.score_threshold,
        )

        response = await self.update_memories_agent(
            user_id=user_id,
            messages=messages,
            existing_memories=retrieved_memories,
        )

        return response

    async def update_memories_agent(
        self,
        user_id: int | str,
        messages: list[dict],
        existing_memories: list[RetrievedMemory],
    ) -> str:
        def get_point_id_from_memory_id(memory_id: int) -> str:
            if memory_id < 0 or memory_id >= len(existing_memories):
                raise IndexError(f"Invalid memory_id index: {memory_id}")

            return existing_memories[memory_id].point_id

        async def add_memory(
            memory_text: str,
            categories: list[str],
        ) -> str:
            """
            Add the new memory into the database.

            Args:
                memory_text: Simple atomic factoid to store as memory.
                categories: Memory categories.
            """
            print("Adding memory:", memory_text)
            print("Categories:", categories)

            embeddings = await self.embedding_provider.generate_embeddings(
                [memory_text]
            )

            await self.provider.insert_memories(
                memories=[
                    EmbeddedMemory(
                        user_id=user_id,
                        memory_text=memory_text,
                        categories=categories,
                        date=datetime.now().strftime("%Y-%m-%d %H:%M"),
                        embedding=embeddings[0],
                    )
                ]
            )

            return f"Memory: '{memory_text}' was added to DB"

        async def update(
            memory_id: int,
            updated_memory_text: str,
            categories: list[str],
        ) -> str:
            """
            Update memory_id to use updated_memory_text.

            Args:
                memory_id: Integer index of the memory to replace.
                updated_memory_text: Simple atomic factoid to replace the old memory with the new memory.
                categories: Use existing categories or create new ones if required.
            """
            if memory_id < 0 or memory_id >= len(existing_memories):
                return f"Invalid memory_id index: {memory_id}"

            print(
                "Memory updating:",
                "\nOriginal:",
                existing_memories[memory_id].memory_text,
                "\nNew memory text:",
                updated_memory_text,
            )

            point_id = get_point_id_from_memory_id(memory_id)

            await self.provider.delete_records([point_id])

            embeddings = await self.embedding_provider.generate_embeddings(
                [updated_memory_text]
            )

            await self.provider.insert_memories(
                memories=[
                    EmbeddedMemory(
                        user_id=user_id,
                        memory_text=updated_memory_text,
                        categories=categories,
                        date=datetime.now().strftime("%Y-%m-%d %H:%M"),
                        embedding=embeddings[0],
                    )
                ]
            )

            return f"Memory {memory_id} has been updated to: '{updated_memory_text}'"

        async def delete(
            memory_ids: list[int],
        ) -> str:
            """
            Remove these memory_ids from the database.

            Args:
                memory_ids: Integer indexes of memories to delete.
            """
            print("Deleting these memories")

            point_ids: list[str] = []

            for memory_id in memory_ids:
                if memory_id < 0 or memory_id >= len(existing_memories):
                    continue

                print(existing_memories[memory_id].memory_text)
                point_ids.append(get_point_id_from_memory_id(memory_id))

            if not point_ids:
                return "No valid memories to delete"

            await self.provider.delete_records(point_ids)

            return f"Memory {memory_ids} deleted"

        async def noop() -> str:
            """
            Call this if no action is required.
            """
            return "No action done"

        memory_updater = dspy.ReAct(
            UpdateMemorySignature,
            tools=[
                add_memory,
                update,
                delete,
                noop,
            ],
            max_iters=self.max_iters,
        )

        memory_ids = [
            MemoryWithIds(
                memory_id=index,
                memory_text=memory.memory_text,
                memory_categories=memory.categories,
            )
            for index, memory in enumerate(existing_memories)
        ]

        with dspy.context(lm=self.lm):
            output = await memory_updater.acall(
                messages=messages,
                existing_memories=memory_ids,
            )

        return output.summary

    def _get_latest_user_message(
        self,
        messages: list[dict],
    ) -> str:
        user_messages = [
            message["content"]
            for message in messages
            if message.get("role") == "user" and message.get("content")
        ]

        if not user_messages:
            raise ValueError("No user message found in messages.")

        return user_messages[-1]