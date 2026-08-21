from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

@dataclass
class ContextValue:
    """A runtime context value with its source."""

    value: Any
    source: str | None = None

@dataclass
class AgentContext:
    """Information needed while processing one task."""

    task_brief: dict[str, Any]
    runtime_data: dict[str, Any] = field(default_factory=dict)
    memory_context: dict = field(
        default_factory=dict
    )
    execution_context: Any | None = None

    def set_runtime_value(
        self,
        name: str,
        value: Any,
        source: str | None = None,
    ) -> None:

        self.runtime_data[name] = ContextValue(
            value=value,
            source=source,
        )
        
    def get_runtime_value(
        self,
        name: str,
        default: Any = None,
    ) -> Any:
        runtime_value = self.runtime_data.get(
            name
        )

        if runtime_value is None:
            return default

        return runtime_value.value


@dataclass
class ContextSnapshot:
    """A snapshot of context provided to an LLM call."""

    task_id: str
    context_type: str
    data: dict[str, Any]
    version: int = 1
