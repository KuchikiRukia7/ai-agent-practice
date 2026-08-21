from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MemoryItem:
    """
    Represents one piece of long-term memory.
    """

    key: str
    value: str
    memory_type: str
    source: str


class MemoryStore:
    """
    Simple in-memory storage for MemoryItem objects.

    This is the first version of Memory storage.
    Later it can be replaced by database/vector storage.
    """

    def __init__(self):
        self.memories: list[MemoryItem] = []


    def save(self, memory: MemoryItem) -> None:
        """
        Save a memory item.
        """

        self.memories.append(memory)


    def get(self, key: str) -> Optional[MemoryItem]:
        """
        Retrieve memory by key.
        """

        for memory in self.memories:
            if memory.key == key:
                return memory

        return None


    def all(self) -> list[MemoryItem]:
        """
        Return all stored memories.
        """

        return self.memories