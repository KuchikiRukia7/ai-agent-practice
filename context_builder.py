from typing import Any


class ContextBuilder:
    """Build LLM-facing context from agent information."""

    def build_execution_context(
        self,
        task_brief: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "task_brief": task_brief,
        }

    def build_tool_selection_context(
        self,
        task_brief: dict[str, Any],
        tools: list[Any],
    ) -> dict[str, Any]:

        available_tools = [
            tool.to_schema()
            for tool in tools
        ]

        return {
            "task_brief": task_brief,
            "available_tools": available_tools,
        }