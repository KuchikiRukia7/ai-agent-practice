import pytest

from agent import (
    ActionType,
    Agent,
    AgentAction,
    TaskStatus,
    TaskTransitionError,
    create_task,
)
from executor import Executor
from runtime import AgentRuntime
from tools import Tool, ToolRegistry


def make_task(missing_information=None):
    return create_task(
        {
            "summary": "Prepare a meeting notice.",
            "deliverable": "A meeting notice.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": missing_information or [],
        }
    )


def response_generator(system_prompt, user_prompt):
    return "Generated result"


def make_response_runtime():
    return AgentRuntime(
        agent=Agent(text_generator=response_generator),
        planner=None,
        executor=Executor(),
    )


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


def sensitive_action():
    return AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "sensitive_operation",
            "arguments": {"value": "test"},
            "confirmed": False,
        },
    )


def test_runtime_resumes_waiting_input_after_all_fields_are_provided():
    runtime = make_response_runtime()
    task = make_task(["Meeting date"])

    runtime.run(task)
    result = runtime.resume_with_input(
        task,
        {"Meeting date": "2026-08-22"},
    )

    assert result is task
    assert task.status == TaskStatus.COMPLETED
    assert task.final_output == "Generated result"
    assert task.context.get_runtime_value(
        "resolved_information"
    ) == {
        "Meeting date": "2026-08-22",
    }
    assert [event.event_type for event in task.trace] == [
        "runtime_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_waiting_for_input",
        "input_received",
        "task_ready",
        "runtime_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "runtime_completed",
    ]


def test_runtime_keeps_waiting_when_input_is_incomplete():
    runtime = make_response_runtime()
    task = make_task(["Meeting date", "Meeting location"])

    runtime.run(task)
    result = runtime.resume_with_input(
        task,
        {"Meeting date": "2026-08-22"},
    )

    assert result is task
    assert task.status == TaskStatus.WAITING_FOR_INPUT
    assert task.action.payload["missing_information"] == [
        "Meeting location",
    ]
    assert task.observation.ok is True


def test_runtime_rejects_unexpected_resume_input():
    runtime = make_response_runtime()
    task = make_task(["Meeting date"])

    runtime.run(task)

    with pytest.raises(
        ValueError,
        match="Unexpected input fields",
    ):
        runtime.resume_with_input(
            task,
            {"Unknown field": "value"},
        )

    assert task.status == TaskStatus.WAITING_FOR_INPUT


def test_runtime_resumes_sensitive_tool_after_confirmation():
    runtime = make_sensitive_runtime()
    task = make_task()

    runtime.run_action(task, sensitive_action())
    result = runtime.resume_with_confirmation(task, True)

    assert result is task
    assert task.status == TaskStatus.COMPLETED
    assert task.final_output == "Executed: test"
    assert task.action.payload["confirmed"] is True


def test_runtime_fails_task_when_confirmation_is_denied():
    runtime = make_sensitive_runtime()
    task = make_task()

    runtime.run_action(task, sensitive_action())
    result = runtime.resume_with_confirmation(task, False)

    assert result is task
    assert task.status == TaskStatus.FAILED
    assert task.error == "Tool execution was not confirmed."
    assert task.observation.data == "sensitive_operation"


def test_runtime_rejects_restarting_terminal_task():
    runtime = make_response_runtime()
    task = make_task()

    runtime.run(task)

    with pytest.raises(
        TaskTransitionError,
        match="Task cannot be started from status: completed",
    ):
        runtime.run(task)


def test_task_status_setter_rejects_invalid_transition():
    task = make_task()

    with pytest.raises(
        TaskTransitionError,
        match="created -> completed",
    ):
        task.status = TaskStatus.COMPLETED
