"""Application Composition Root for the Agent Runtime.

This module owns the default dependency graph used by the CLI and provides
optional overrides for tests or embedding applications.
"""

from __future__ import annotations

from agent import Agent
from context_builder import ContextBuilder
from executor import Executor
from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from planner import Planner
from runtime import AgentRuntime
from runtime_protocols import (
    ActionExecutorProtocol,
    AgentProtocol,
    ExecutionContextBuilderProtocol,
    LegacyExecutorProtocol,
    MemoryManagerProtocol,
    PlanExecutorProtocol,
    PlannerProtocol,
    TextGeneratorProtocol,
)
from tools import ToolRegistry, create_default_tool_registry


def create_application_runtime(
    *,
    agent: AgentProtocol | None = None,
    text_generator: TextGeneratorProtocol | None = None,
    planner: PlannerProtocol | None = None,
    executor: (
        ActionExecutorProtocol
        | PlanExecutorProtocol
        | LegacyExecutorProtocol
        | None
    ) = None,
    tool_registry: ToolRegistry | None = None,
    memory_store: MemoryStore | None = None,
    memory_policy: MemoryPolicy | None = None,
    memory_manager: MemoryManagerProtocol | None = None,
    context_builder: ExecutionContextBuilderProtocol | None = None,
) -> AgentRuntime:
    """Build the default Runtime dependency graph.

    Explicit component arguments take precedence over defaults. A custom
    Agent takes precedence over ``text_generator``; the generator is used
    only when the default Agent is created.
    """
    resolved_agent = agent
    if resolved_agent is None:
        if text_generator is None:
            resolved_agent = Agent()
        else:
            resolved_agent = Agent(text_generator=text_generator)

    resolved_planner = (
        planner
        if planner is not None
        else Planner()
    )

    resolved_memory_manager = memory_manager
    if resolved_memory_manager is None:
        resolved_store = (
            memory_store
            if memory_store is not None
            else MemoryStore()
        )
        resolved_policy = (
            memory_policy
            if memory_policy is not None
            else MemoryPolicy()
        )
        resolved_memory_manager = MemoryManager(
            resolved_store,
            resolved_policy,
        )

    resolved_executor = executor
    if resolved_executor is None:
        resolved_registry = (
            tool_registry
            if tool_registry is not None
            else create_default_tool_registry()
        )
        resolved_executor = Executor(
            tool_registry=resolved_registry,
        )

    resolved_context_builder = context_builder
    if resolved_context_builder is None:
        memory_retriever = getattr(
            resolved_memory_manager,
            "retriever",
            None,
        )
        resolved_context_builder = ContextBuilder(
            memory_retriever=memory_retriever,
        )

    return AgentRuntime(
        agent=resolved_agent,
        planner=resolved_planner,
        executor=resolved_executor,
        memory_manager=resolved_memory_manager,
        context_builder=resolved_context_builder,
    )
