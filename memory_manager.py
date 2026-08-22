from memory import MemoryItem, MemoryStore
from memory_policy import MemoryPolicy
from memory_retriever import MemoryRetriever


class MemoryManager:
    """
    Coordinates memory writing and retrieval.
    """

    def __init__(
        self,
        store: MemoryStore,
        policy: MemoryPolicy,
        default_memory_keys: tuple[str, ...] = ("language",),
    ):
        self.store = store
        self.policy = policy
        self.retriever = MemoryRetriever(store)
        self.default_memory_keys = default_memory_keys


    def remember(
        self,
        key: str,
        value: str,
        memory_type: str,
        source: str,
    ) -> bool:
        """
        Decide whether to store information.
        """

        if not self.policy.should_store(value):
            return False


        memory = MemoryItem(
            key=key,
            value=value,
            memory_type=memory_type,
            source=source,
        )


        self.store.save(memory)

        return True



    def retrieve(
        self,
        key: str,
    ) -> MemoryItem | None:
        """
        Retrieve memory by key.
        """

        return self.store.get(key)

    def retrieve_for_task(self, task_text: str) -> dict[str, str]:
        """Retrieve task-relevant memories plus configured defaults."""
        result = dict(self.retriever.retrieve(task_text))

        for key in self.default_memory_keys:
            if key in result:
                continue

            memory = self.store.get(key)
            if memory is not None:
                result[key] = memory.value

        return result
