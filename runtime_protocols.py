"""Structural contracts used by the Agent Runtime.

The runtime intentionally depends on small protocols instead of concrete
implementations.  The protocols describe the methods that the current
runtime paths already use; they do not introduce a new execution model.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from execution_contract import ExecutionRequest, ExecutionResult


@runtime_checkable
class TextGeneratorProtocol(Protocol):
    """Generate text from a system prompt and a user prompt."""

    def __call__(self, system_prompt: str, user_prompt: str) -> str:
        ...


@runtime_checkable
class AgentProtocol(Protocol):
    """Minimum reasoning contract required by ``AgentRuntime``."""

    def decide(self, task: Any) -> Any:
        ...


@runtime_checkable
class ActionAgentProtocol(AgentProtocol, Protocol):
    """Optional action-oriented contract used by the current Agent flow."""

    def select_action(
        self,
        task: Any,
        decision: Any,
        *,
        available_tools: list[Any] | None = None,
        selection_context: Any = None,
    ) -> Any:
        ...

    def generate_response(
        self,
        task: Any,
        execution_context: Any = None,
    ) -> str:
        ...


@runtime_checkable
class PlannerProtocol(Protocol):
    """Create a plan for a task."""

    def create_plan(self, task: Any) -> Any:
        ...


@runtime_checkable
class ActionExecutorProtocol(Protocol):
    """Execute Agent actions and expose the tool catalog."""

    def execute_action(self, action: Any) -> Any:
        ...

    def list_tools(self) -> list[Any]:
        ...

    def has_available_tools(self) -> bool:
        ...


@runtime_checkable
class PlanExecutorProtocol(Protocol):
    """Execute a structured plan."""

    def execute_plan(self, plan: Any) -> Any:
        ...


@runtime_checkable
class LegacyExecutorProtocol(Protocol):
    """Compatibility contract for older executors exposing ``execute``."""

    def execute(self, plan: Any) -> Any:
        ...


@runtime_checkable
class ExecutionDispatcherProtocol(Protocol):
    """Dispatch normalized action and plan requests."""

    def execute_request(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        ...


@runtime_checkable
class ExecutionContextBuilderProtocol(Protocol):
    """Build the context snapshot used for task execution."""

    def build_execution_context(
        self,
        task_id: str,
        context: Any,
    ) -> Any:
        ...


@runtime_checkable
class ToolSelectionContextBuilderProtocol(Protocol):
    """Build the context snapshot used for tool selection."""

    def build_tool_selection_context(
        self,
        task_id: str,
        task_brief: dict[str, Any],
        tools: list[Any],
    ) -> Any:
        ...


@runtime_checkable
class MemoryManagerProtocol(Protocol):
    """Read and write task-related memory."""

    def retrieve(self, key: str) -> Any:
        ...

    def remember(self, *args: Any, **kwargs: Any) -> Any:
        ...


@runtime_checkable
class TaskAwareMemoryManagerProtocol(Protocol):
    """Retrieve memories using the current task context."""

    def retrieve_for_task(self, task_text: str) -> dict[str, Any]:
        ...
