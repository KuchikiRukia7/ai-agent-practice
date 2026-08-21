from agent import TaskStatus, create_task
from runtime import AgentRuntime


class LifecycleAgent:
    def decide(self, task):
        return True


class RejectingAgent:
    def decide(self, task):
        return False


class LifecyclePlanner:
    def create_plan(self, task):
        return "plan"


class SuccessfulExecutor:
    def execute(self, plan):
        return "result"


class FailingExecutor:
    def execute(self, plan):
        raise RuntimeError("execution failed")


def make_task():
    return create_task(
        {
            "summary": "Run a task",
            "deliverable": "A result",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )


def test_runtime_starts_and_completes_task():
    task = make_task()
    runtime = AgentRuntime(
        agent=LifecycleAgent(),
        planner=LifecyclePlanner(),
        executor=SuccessfulExecutor(),
    )

    result = runtime.run(task)

    assert result is task
    assert task.status == TaskStatus.COMPLETED
    assert task.final_output == "result"
    assert [event.event_type for event in task.trace] == [
        "runtime_started",
        "plan_created",
        "execution_finished",
        "runtime_completed",
    ]


def test_runtime_marks_rejected_task_as_failed():
    task = make_task()
    runtime = AgentRuntime(
        agent=RejectingAgent(),
        planner=LifecyclePlanner(),
        executor=SuccessfulExecutor(),
    )

    result = runtime.run(task)

    assert result is task
    assert task.status == TaskStatus.FAILED
    assert task.error == "Agent decision did not approve execution."


def test_runtime_handles_execution_failure():
    task = make_task()
    runtime = AgentRuntime(
        agent=LifecycleAgent(),
        planner=LifecyclePlanner(),
        executor=FailingExecutor(),
    )

    result = runtime.run(task)

    assert result is task
    assert task.status == TaskStatus.FAILED
    assert task.error == "execution failed"
    assert task.trace[-1].event_type == "runtime_failed"
