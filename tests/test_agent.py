from llm import LLMError

from agent import (
    ActionType,
    Agent,
    DecisionType,
    TaskStatus,
    create_task,
)

def fake_text_generator(system_prompt, user_prompt):
    return "Generated task result."

def make_brief(missing_information=None):
    if missing_information is None:
        missing_information = []

    return {
        "summary": "Prepare a meeting notice.",
        "deliverable": "A meeting notice.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": missing_information,
    }


def test_create_task_has_id_and_created_status():
    task = create_task(make_brief())

    assert task.task_id
    assert task.status == TaskStatus.CREATED


def test_agent_completes_task_when_information_is_complete():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "Generated task result."

def test_agent_waits_when_information_is_missing():
    task = create_task(
        make_brief(
            missing_information=[
                "Meeting date",
                "Meeting location",
            ]
        )
    )
    agent = Agent()

    result = agent.run(task)

    assert result.status == TaskStatus.WAITING_FOR_INPUT

def test_agent_records_execution_lifecycle():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    assert (
        result.decision.decision_type
        == DecisionType.PROCEED
    )

    assert (
        result.action.action_type
        == ActionType.GENERATE_RESPONSE
    )

    assert result.observation.ok is True
    assert result.observation.data == "Generated task result."
    assert result.status == TaskStatus.COMPLETED


def test_agent_records_request_input_action_when_information_is_missing():
    task = create_task(
        make_brief(
            missing_information=[
                "Loan amount",
                "Interest rate",
            ]
        )
    )
    agent = Agent()

    result = agent.run(task)

    assert (
        result.decision.decision_type
        == DecisionType.WAIT_FOR_INPUT
    )

    assert (
        result.action.action_type
        == ActionType.REQUEST_INPUT
    )

    assert result.action.payload["missing_information"] == [
        "Loan amount",
        "Interest rate",
    ]

    assert result.observation.ok is True

def empty_text_generator(system_prompt, user_prompt):
    return ""


def test_agent_fails_when_execution_produces_empty_output():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=empty_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.FAILED
    assert result.final_output == ""
    assert result.error == (
        "Task execution produced no final output."
    )
    assert result.trace[-1].event_type == "task_failed"


def test_completed_task_records_trace_events():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_completed",
    ]


def test_waiting_task_records_trace_events():
    task = create_task(
        make_brief(
            missing_information=[
                "Loan amount",
            ]
        )
    )

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_waiting_for_input",
    ]

def failing_text_generator(system_prompt, user_prompt):
    raise LLMError("Simulated LLM failure.")

def test_agent_records_llm_failure():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=failing_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.FAILED

    assert result.error == "Simulated LLM failure."

    assert result.observation.ok is False

    assert result.observation.message == (
        "Task execution failed."
    )

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "task_failed",
    ]