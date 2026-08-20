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