from agent import Agent, create_task
from agent_context import ContextSnapshot
from executor import Executor
from runtime import AgentRuntime


def make_brief():
    return {
        "summary": "Original summary",
        "deliverable": "Original output",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }


class FakeContextBuilder:
    def build_execution_context(
        self,
        task_id,
        context,
    ):
        return ContextSnapshot(
            task_id=task_id,
            context_type="execution",
            data={
                "task_brief": {
                    "summary": "ContextBuilder summary"
                }
            },
        )


def fake_text_generator(
    system_prompt,
    user_prompt,
):
    assert "ContextBuilder summary" in user_prompt
    return "Generated result"


def test_runtime_execution_uses_context_builder():

    task = create_task(make_brief())

    runtime = AgentRuntime(
        agent=Agent(text_generator=fake_text_generator),
        planner=None,
        executor=Executor(),
        context_builder=FakeContextBuilder(),
    )

    result = runtime.run(task)

    assert result.final_output == (
        "Generated result"
    )
