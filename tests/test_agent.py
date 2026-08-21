from agent import (
    ActionType,
    Agent,
    DecisionType,
    create_task,
)
from agent_context import ContextSnapshot
from tools import Tool, add_numbers


def make_brief(missing_information=None):
    return {
        "summary": "Prepare a meeting notice.",
        "deliverable": "A meeting notice.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": missing_information or [],
    }


def test_create_task_has_id_and_created_status():
    task = create_task(make_brief())

    assert task.task_id
    assert task.status.value == "created"


def test_agent_decides_to_proceed_when_information_is_complete():
    decision = Agent().decide(create_task(make_brief()))

    assert decision.decision_type == DecisionType.PROCEED


def test_agent_decides_to_wait_when_information_is_missing():
    decision = Agent().decide(
        create_task(make_brief(["Meeting date"]))
    )

    assert decision.decision_type == DecisionType.WAIT_FOR_INPUT


def test_agent_selects_request_input_without_runtime_side_effects():
    task = create_task(make_brief(["Meeting date"]))
    decision = Agent().decide(task)

    action = Agent().select_action(task, decision)

    assert action.action_type == ActionType.REQUEST_INPUT
    assert action.payload["missing_information"] == ["Meeting date"]
    assert task.status.value == "created"


def test_agent_selects_generate_response_without_tool_registry():
    task = create_task(make_brief())
    decision = Agent().decide(task)

    action = Agent().select_action(task, decision)

    assert action.action_type == ActionType.GENERATE_RESPONSE


def test_agent_maps_tool_selection_to_call_action():
    task = create_task(make_brief())
    decision = Agent().decide(task)
    tool = Tool(
        name="add_numbers",
        description="Add two numbers.",
        handler=add_numbers,
        parameters={
            "a": {"type": "number", "required": True},
            "b": {"type": "number", "required": True},
        },
    )
    context = ContextSnapshot(
        task_id=task.task_id,
        context_type="tool_selection",
        data={"task_brief": task.context.task_brief, "available_tools": []},
    )

    action = Agent(
        text_generator=lambda system, user: (
            '{"action": "call_tool", '
            '"tool_name": "add_numbers", '
            '"arguments": {"a": 2, "b": 3}}'
        ),
    ).select_action(
        task,
        decision,
        available_tools=[tool],
        selection_context=context,
    )

    assert action.action_type == ActionType.CALL_TOOL
    assert action.payload["tool_name"] == "add_numbers"


def test_agent_generates_response_from_runtime_context():
    task = create_task(make_brief())
    snapshot = ContextSnapshot(
        task_id=task.task_id,
        context_type="execution",
        data={"task_brief": {"summary": "Prepared by Runtime"}},
    )
    prompts = []

    def generator(system_prompt, user_prompt):
        prompts.append(user_prompt)
        return "Generated result"

    result = Agent(text_generator=generator).generate_response(
        task,
        execution_context=snapshot,
    )

    assert result == "Generated result"
    assert "Prepared by Runtime" in prompts[0]
