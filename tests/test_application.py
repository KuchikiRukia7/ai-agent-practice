from agent import Agent, create_task
from application import create_application_runtime
from context_builder import ContextBuilder
from executor import Executor
from memory_manager import MemoryManager
from planner import Planner
from runtime import AgentRuntime
from tools import ToolRegistry


def test_application_root_builds_default_runtime_graph():
    runtime = create_application_runtime(
        text_generator=lambda system, user: "Generated result",
    )

    assert isinstance(runtime, AgentRuntime)
    assert isinstance(runtime.agent, Agent)
    assert isinstance(runtime.planner, Planner)
    assert isinstance(runtime.executor, Executor)
    assert isinstance(runtime.executor.tool_registry, ToolRegistry)
    assert isinstance(runtime.memory_manager, MemoryManager)
    assert isinstance(runtime.context_builder, ContextBuilder)
    assert (
        runtime.context_builder.memory_retriever
        is runtime.memory_manager.retriever
    )


def test_application_root_preserves_explicit_component_overrides():
    agent = object()
    planner = object()
    executor = object()
    memory_manager = object()
    context_builder = object()

    runtime = create_application_runtime(
        agent=agent,
        planner=planner,
        executor=executor,
        memory_manager=memory_manager,
        context_builder=context_builder,
    )

    assert runtime.agent is agent
    assert runtime.planner is planner
    assert runtime.executor is executor
    assert runtime.memory_manager is memory_manager
    assert runtime.context_builder is context_builder


def test_application_root_runtime_executes_default_cli_path():
    def generator(system_prompt, user_prompt):
        if "tool-selection component" in system_prompt:
            return (
                '{"action": "generate_response", '
                '"tool_name": null, "arguments": {}}'
            )
        return "Generated result"

    runtime = create_application_runtime(
        text_generator=generator,
    )
    task = create_task(
        {
            "summary": "Prepare a result.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    result = runtime.run(task)

    assert result.final_output == "Generated result"
