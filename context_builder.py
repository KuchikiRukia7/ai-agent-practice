from typing import Any

from agent_context import (
    ContextSnapshot,
    ContextValue,
)


class ContextBuilder:
    """Build LLM-facing context from agent information."""

    def build_execution_context(
        self,
        task_id: str,
        task_brief: dict[str, Any],
    ) -> ContextSnapshot:

        return ContextSnapshot(
            task_id=task_id,
            context_type="execution",
            data={
                "task_brief": task_brief,
            },
        )

    def build_tool_selection_context(
        self,
        task_id: str,
        task_brief: dict[str, Any],
        tools: list[Any],
    ) -> ContextSnapshot:

        available_tools = [
            tool.to_schema()
            for tool in tools
        ]

        return ContextSnapshot(
            task_id=task_id,
            context_type="tool_selection",
            data={
                "task_brief": task_brief,
                "available_tools": available_tools,
            },
        )

    def select_runtime_context(
        self,
        runtime_data: dict[str, ContextValue],
    ) -> dict[str, Any]:
        return {
            name: context_value.value
            for name, context_value in runtime_data.items()
        }