from dataclasses import dataclass


@dataclass
class ContextPolicy:
    """Rules controlling what enters a context snapshot."""

    include_runtime_context: bool = False
    include_memory_context: bool = True
