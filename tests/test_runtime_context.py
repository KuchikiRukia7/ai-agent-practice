from agent import create_task
from runtime import AgentRuntime


class ContextAgent:
    def decide(self, task):
        return False


class FakeContextBuilder:
    def build_execution_context(self, task_id, context):
        return {
            "task_id": task_id,
            "built": True,
        }


def test_runtime_builds_context_before_agent_decision():
    task = create_task(
        {
            "summary": "Build context",
            "deliverable": "A result",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    runtime = AgentRuntime(
        agent=ContextAgent(),
        planner=None,
        executor=None,
        context_builder=FakeContextBuilder(),
    )

    runtime.run(task)

    assert task.context.execution_context["task_id"] == task.task_id
    assert task.context.execution_context["built"] is True
