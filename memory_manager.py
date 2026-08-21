from memory import MemoryItem, MemoryStore
from memory_policy import MemoryPolicy


class MemoryManager:
    """
    Coordinates memory writing and retrieval.
    """

    def __init__(
        self,
        store: MemoryStore,
        policy: MemoryPolicy,
    ):
        self.store = store
        self.policy = policy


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