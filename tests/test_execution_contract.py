from agent import (
    ActionType,
    AgentAction,
    AgentObservation,
    create_task,
)
from execution_contract import (
    ExecutionRequest,
    ExecutionRequestKind,
    ExecutionResult,
)


def make_task():
    return create_task(
        {
            "summary": "Execute a task.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )


def test_action_request_keeps_task_and_action_together():
    task = make_task()
    action = AgentAction(
        action_type=ActionType.REQUEST_INPUT,
        payload={"missing_information": ["A field"]},
    )

    request = ExecutionRequest.for_action(task, action)

    assert request.kind == ExecutionRequestKind.ACTION
    assert request.task is task
    assert request.payload is action


def test_plan_request_contains_plan_payload():
    plan = object()

    request = ExecutionRequest.for_plan(plan)

    assert request.kind == ExecutionRequestKind.PLAN
    assert request.task is None
    assert request.payload is plan


def test_execution_result_preserves_observation_failure_details():
    result = ExecutionResult.from_observation(
        AgentObservation(
            ok=False,
            message="Confirmation required.",
            data="sensitive_operation",
            waiting_for_confirmation=True,
        )
    )

    assert result.ok is False
    assert result.data == "sensitive_operation"
    assert result.error == "sensitive_operation"
    assert result.message == "Confirmation required."
    assert result.waiting_for_confirmation is True
