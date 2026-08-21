from memory import MemoryStore


class MemoryRetriever:
    """
    Retrieve relevant memories for current task.
    """

    def __init__(
        self,
        store: MemoryStore,
    ):
        self.store = store


    def retrieve(
        self,
        task: str,
    ) -> dict:
        """
        Return memories related to task.
        """

        result = {}


        memories = self.store.all()


        for memory in memories:

            if memory.key in task:

                result[memory.key] = (
                    memory.value
                )


        return result