from llm import LLMError
from agent import (
    ActionType,
    Agent,
    AgentAction,
    TaskStatus,
    create_task,
)
from executor import Executor
from tools import Tool, ToolRegistry, add_numbers
from runtime import AgentRuntime


def make_task(missing_information=None):
    return create_task(
        {
            "summary": "Prepare a result.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": missing_information or [],
        }
    )


def make_registry():
    registry = ToolRegistry()
    registry.register(
        Tool(
            name="add_numbers",
            description="Add two numbers.",
            handler=add_numbers,
            parameters={
                "a": {"type": "number", "required": True},
                "b": {"type": "number", "required": True},
            },
        )
    )
    return registry


def response_generator(system_prompt, user_prompt):
    return "Generated result"


def test_runtime_runs_agent_response_action():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=response_generator),
        planner=None,
        executor=Executor(),
    )

    result = runtime.run(task)

    assert result is task
    assert task.action.action_type == ActionType.GENERATE_RESPONSE
    assert task.final_output == "Generated result"
    assert task.status == TaskStatus.COMPLETED


def test_runtime_preserves_agent_wait_for_input_decision():
    task = make_task(["The missing field"])
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(),
    )

    result = runtime.run(task)

    assert result is task
    assert task.action.action_type == ActionType.REQUEST_INPUT
    assert task.status == TaskStatus.WAITING_FOR_INPUT
    assert task.observation.ok is True


def test_runtime_executes_agent_tool_action_through_executor():
    def tool_generator(system_prompt, user_prompt):
        if "tool-selection component" in system_prompt:
            return (
                '{"action": "call_tool", '
                '"tool_name": "add_numbers", '
                '"arguments": {"a": 12, "b": 8}}'
            )
        return "unused"

    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=tool_generator),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )

    result = runtime.run(task)

    assert result is task
    assert task.action.action_type == ActionType.CALL_TOOL
    assert task.observation.ok is True
    assert task.final_output == "20"
    assert task.status == TaskStatus.COMPLETED


def test_runtime_fails_when_response_is_empty():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=lambda system, user: ""),
        planner=None,
        executor=Executor(),
    )

    runtime.run(task)

    assert task.status == TaskStatus.FAILED
    assert task.final_output == ""
    assert task.error == "Task execution produced no final output."


def test_runtime_records_response_action_lifecycle():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=response_generator),
        planner=None,
        executor=Executor(),
    )

    runtime.run(task)

    assert [event.event_type for event in task.trace] == [
        "runtime_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "runtime_completed",
    ]


def test_runtime_records_waiting_input_lifecycle():
    task = make_task(["The missing field"])
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(),
    )

    runtime.run(task)

    assert [event.event_type for event in task.trace] == [
        "runtime_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_waiting_for_input",
    ]


def test_runtime_records_llm_failure_as_observation():
    def failing_generator(system_prompt, user_prompt):
        raise LLMError("Simulated LLM failure.")

    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=failing_generator),
        planner=None,
        executor=Executor(),
    )

    runtime.run(task)

    assert task.status == TaskStatus.FAILED
    assert task.error == "Simulated LLM failure."
    assert task.observation.ok is False
    assert task.observation.message == "Task execution failed."


def test_runtime_executes_direct_tool_action():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {"a": 12, "b": 8},
        },
    )

    result = runtime.run_action(task, action)

    assert result.status == TaskStatus.COMPLETED
    assert result.observation.data == "20"


def test_runtime_reports_unknown_tool_failure():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={"tool_name": "missing_tool", "arguments": {}},
    )

    runtime.run_action(task, action)

    assert task.status == TaskStatus.FAILED
    assert task.error == "Unknown tool: missing_tool"
    assert task.observation.ok is False


def test_runtime_reports_missing_tool_registry():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(),
    )
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {"a": 12, "b": 8},
        },
    )

    runtime.run_action(task, action)

    assert task.status == TaskStatus.FAILED
    assert task.error == (
        "Tool execution failed because no tool registry is configured."
    )


def test_runtime_records_direct_tool_action_lifecycle():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {"a": 12, "b": 8},
        },
    )

    runtime.run_action(task, action)

    assert [event.event_type for event in task.trace] == [
        "action_selected",
        "observation_received",
        "runtime_completed",
    ]


def test_runtime_fails_on_invalid_tool_selection():
    def invalid_generator(system_prompt, user_prompt):
        if "tool-selection component" in system_prompt:
            return (
                '{"action": "call_tool", '
                '"tool_name": "missing_tool", "arguments": {}}'
            )
        return "unused"

    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(text_generator=invalid_generator),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )

    runtime.run(task)

    assert task.status == TaskStatus.FAILED
    assert task.error == "Unknown selected tool: missing_tool"
    assert task.observation.ok is False


def make_sensitive_runtime():
    registry = ToolRegistry()
    registry.register(
        Tool(
            name="sensitive_operation",
            description="Perform a sensitive operation.",
            handler=lambda value: f"Executed: {value}",
            parameters={
                "value": {"type": "string", "required": True},
            },
            requires_confirmation=True,
        )
    )
    return AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=registry),
    )


def sensitive_action(confirmed=False):
    return AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "sensitive_operation",
            "arguments": {"value": "test"},
            "confirmed": confirmed,
        },
    )


def test_runtime_waits_for_sensitive_tool_confirmation():
    task = make_task()

    result = make_sensitive_runtime().run_action(
        task,
        sensitive_action(),
    )

    assert result.status == TaskStatus.WAITING_FOR_CONFIRMATION
    assert result.observation.ok is False
    assert result.observation.message == (
        "Tool execution requires confirmation."
    )


def test_runtime_executes_sensitive_tool_after_confirmation():
    task = make_task()

    result = make_sensitive_runtime().run_action(
        task,
        sensitive_action(confirmed=True),
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "Executed: test"


def test_runtime_does_not_require_confirmation_for_normal_tool():
    task = make_task()
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {"a": 12, "b": 8},
        },
    )

    result = runtime.run_action(task, action)

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "20"


def test_runtime_records_confirmation_wait_trace_order():
    task = make_task()

    make_sensitive_runtime().run_action(
        task,
        sensitive_action(),
    )

    assert [event.event_type for event in task.trace] == [
        "action_selected",
        "observation_received",
        "task_waiting_for_confirmation",
    ]
