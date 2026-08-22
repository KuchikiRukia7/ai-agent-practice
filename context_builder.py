from __future__ import annotations

from typing import Any
from context_policy import ContextPolicy
from context_version import ContextVersionManager
from memory_retriever import MemoryRetriever
from agent_context import (
    AgentContext,
    ContextSnapshot,
    ContextValue,
)


class ContextBuilder:
    """Build LLM-facing context from agent information."""

    def __init__(
        self,
        version_manager: ContextVersionManager | None = None,
        memory_retriever: MemoryRetriever | None = None,

    ):
        if version_manager is None:
            version_manager = ContextVersionManager()

        self.version_manager = version_manager
        self.memory_retriever = memory_retriever

    def build_execution_context(
        self,
        task_id: str,
        context: AgentContext,
        policy: ContextPolicy | None = None,
    ) -> ContextSnapshot:
        if policy is None:
            policy = ContextPolicy(
                include_runtime_context=True
            )

        data = {
            "task_brief": context.task_brief,
        }

        if policy.include_memory_context:
            memory_context = context.memory_context
            if not memory_context:
                memory_context = self.build_memory_context(
                    context.task_brief
                )

            if memory_context:
                data["memory_context"] = memory_context

        if policy.include_runtime_context:
            runtime_context = self.build_runtime_context(
                context.runtime_data
            )

            if runtime_context:
                data["runtime_context"] = runtime_context


        return ContextSnapshot(
            task_id=task_id,
            context_type="execution",
            data=data,
            version=self.version_manager.next_version(task_id),
        )

    def build_tool_selection_context(
        self,
        task_id: str,
        task_brief: dict[str, Any],
        tools: list[Any],
        policy: ContextPolicy | None = None,
    ) -> ContextSnapshot:

        if policy is None:
            policy = ContextPolicy(
                include_runtime_context=False
            )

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
            version=self.version_manager.next_version(task_id),
        )

    def select_runtime_context(
        self,
        runtime_data: dict[str, ContextValue],
    ) -> dict[str, Any]:
        """Compatibility alias for the runtime-context builder."""
        return self.build_runtime_context(runtime_data)

    def build_runtime_context(
        self,
        runtime_data: dict[str, ContextValue],
    ) -> dict[str, Any]:
        return {
            name: context_value.value
            for name, context_value in runtime_data.items()
        }

    def build_memory_context(
        self,
        task_brief: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Retrieve relevant memories for task.
        """

        if self.memory_retriever is None:
            return {}


        task_text = str(task_brief)


        return self.memory_retriever.retrieve(
            task_text
        )
