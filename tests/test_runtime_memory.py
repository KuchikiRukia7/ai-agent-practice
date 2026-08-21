from agent import create_task
from memory import MemoryItem
from runtime import AgentRuntime


class MemoryAgent:
    def decide(self, task):
        return True


class MemoryPlanner:
    def create_plan(self, task):
        return "plan"


class MemoryExecutor:
    def execute(self, plan):
        return "result"


class FakeMemoryManager:
    def retrieve(self, key):
        assert key == "language"
        return MemoryItem(
            key="language",
            value="Chinese",
            memory_type="preference",
            source="user",
        )


def make_task():
    return create_task(
        {
            "summary": "Use memory",
            "deliverable": "A result",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )


def make_runtime(memory_manager=None):
    return AgentRuntime(
        agent=MemoryAgent(),
        planner=MemoryPlanner(),
        executor=MemoryExecutor(),
        memory_manager=memory_manager,
    )


def test_runtime_loads_memory_into_task_context():
    task = make_task()

    result = make_runtime(FakeMemoryManager()).run(task)

    assert result is task
    assert task.context.memory_context == {
        "language": "Chinese",
    }


def test_runtime_without_memory_manager_uses_empty_context():
    task = make_task()

    result = make_runtime().run(task)

    assert result is task
    assert task.context.memory_context == {}
