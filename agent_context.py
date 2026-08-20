from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentContext:
    """Information needed while processing one task."""

    task_brief: dict[str, Any]
    runtime_data: dict[str, Any] = field(default_factory=dict)

    def set_runtime_value(self, name: str, value: Any) -> None:
        self.runtime_data[name] = value

    def get_runtime_value(
        self,
        name: str,
        default: Any = None,
    ) -> Any:
        return self.runtime_data.get(name, default)
