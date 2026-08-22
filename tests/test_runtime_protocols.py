from agent import Agent
from context_builder import ContextBuilder
from executor import Executor
from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from planner import Planner
from runtime_protocols import (
    ActionAgentProtocol,
    ActionExecutorProtocol,
    AgentProtocol,
    ExecutionContextBuilderProtocol,
    LegacyExecutorProtocol,
    MemoryManagerProtocol,
    PlanExecutorProtocol,
    PlannerProtocol,
    TextGeneratorProtocol,
    ToolSelectionContextBuilderProtocol,
)


class LegacyAgent:
    def decide(self, task):
        return True


class LegacyExecutor:
    def execute(self, plan):
        return plan


def test_current_runtime_components_match_their_protocols():
    agent = Agent(text_generator=lambda system, user: "result")
    executor = Executor()
    context_builder = ContextBuilder()
    memory_manager = MemoryManager(
        MemoryStore(),
        MemoryPolicy(),
    )

    assert isinstance(agent, AgentProtocol)
    assert isinstance(agent, ActionAgentProtocol)
    assert isinstance(executor, ActionExecutorProtocol)
    assert isinstance(executor, PlanExecutorProtocol)
    assert isinstance(context_builder, ExecutionContextBuilderProtocol)
    assert isinstance(
        context_builder,
        ToolSelectionContextBuilderProtocol,
    )
    assert isinstance(memory_manager, MemoryManagerProtocol)
    assert isinstance(Planner(), PlannerProtocol)


def test_legacy_runtime_fakes_remain_structurally_compatible():
    assert isinstance(LegacyAgent(), AgentProtocol)
    assert isinstance(LegacyExecutor(), LegacyExecutorProtocol)


def test_text_generator_protocol_accepts_callable_generator():
    generator = lambda system, user: "result"

    assert isinstance(generator, TextGeneratorProtocol)
