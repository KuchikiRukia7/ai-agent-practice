from agent import Agent, TaskStatus, create_task
from agent_context import AgentContext
from executor import Executor
from runtime import AgentRuntime


def make_brief() -> dict:
    return {
        "summary": "Prepare a meeting notice.",
        "deliverable": "A meeting notice.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }


def fake_text_generator(system_prompt: str, user_prompt: str) -> str:
    return "Generated task result."


def test_task_has_separate_context_and_state_contracts():
    brief = make_brief()
    task = create_task(brief)

    assert isinstance(task.context, AgentContext)
    assert task.context.task_brief is brief
    assert task.state.status == TaskStatus.CREATED


def test_context_runtime_data_can_be_read_and_updated():
    task = create_task(make_brief())

    task.context.set_runtime_value("request_language", "Chinese")

    assert (
        task.context.get_runtime_value("request_language")
        == "Chinese"
    )


def test_agent_updates_state_without_moving_data_into_context():
    task = create_task(make_brief())

    result = AgentRuntime(
        agent=Agent(text_generator=fake_text_generator),
        planner=None,
        executor=Executor(),
    ).run(task)

    assert result.state.status == TaskStatus.COMPLETED
    assert result.status == TaskStatus.COMPLETED
    assert result.state.final_output == "Generated task result."
    assert result.context.task_brief["summary"] == (
        "Prepare a meeting notice."
    )
