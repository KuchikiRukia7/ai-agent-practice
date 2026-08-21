from agent import Agent, create_task
from agent_context import ContextSnapshot
from executor import Executor
from runtime import AgentRuntime
from tools import ToolRegistry


def make_brief() -> dict:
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
                "task_brief": context.task_brief,
            },
        )

    def build_tool_selection_context(
        self,
        task_id,
        task_brief,
        tools,
    ):
        return ContextSnapshot(
            task_id=task_id,
            context_type="tool_selection",
            data={
                "task_brief": {
                    "summary": "ContextBuilder summary"
                },
                "available_tools": [],
            },
        )


def fake_text_generator(system_prompt, user_prompt):
    if "tool-selection component" in system_prompt:
        assert "ContextBuilder summary" in user_prompt
        return """
        {
            "action": "generate_response",
            "tool_name": null,
            "arguments": {}
        }
        """

    return "Generated result"


def test_runtime_passes_context_builder_to_tool_selection():
    task = create_task(make_brief())

    runtime = AgentRuntime(
        agent=Agent(text_generator=fake_text_generator),
        planner=None,
        executor=Executor(tool_registry=ToolRegistry()),
        context_builder=FakeContextBuilder(),
    )

    result = runtime.run(task)

    assert result.final_output == "Generated result"
