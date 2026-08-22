from agent import create_task
from memory import MemoryItem, MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from runtime import AgentRuntime
from runtime_protocols import TaskAwareMemoryManagerProtocol


def test_memory_manager_retrieves_task_memory_and_defaults():
    store = MemoryStore()
    manager = MemoryManager(
        store,
        MemoryPolicy(),
    )

    manager.remember(
        key="project",
        value="我的项目是海上风机研究",
        memory_type="project",
        source="user",
    )
    manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )
    store.save(
        MemoryItem(
            key="food",
            value="pizza",
            memory_type="preference",
            source="user",
        )
    )

    result = manager.retrieve_for_task(
        "project language"
    )

    assert result["project"] == "我的项目是海上风机研究"
    assert result["language"] == "我喜欢Python"
    assert "food" not in result
    assert isinstance(manager, TaskAwareMemoryManagerProtocol)


class TaskAwareMemoryManager:
    def __init__(self):
        self.query = None

    def retrieve_for_task(self, task_text):
        self.query = task_text
        return {"project": "wind-turbine research"}

    def retrieve(self, key):
        raise AssertionError(
            "Runtime should prefer retrieve_for_task()"
        )


class MemoryAwareAgent:
    def __init__(self):
        self.memory_context_seen = None

    def decide(self, task):
        self.memory_context_seen = task.context.memory_context
        return False


def test_runtime_uses_task_aware_memory_before_decision():
    task = create_task(
        {
            "summary": "Use the project context.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )
    memory = TaskAwareMemoryManager()
    agent = MemoryAwareAgent()

    result = AgentRuntime(
        agent=agent,
        planner=None,
        executor=None,
        memory_manager=memory,
    ).run(task)

    assert result is task
    assert "project context" in memory.query
    assert task.context.memory_context == {
        "project": "wind-turbine research",
    }
    assert agent.memory_context_seen == task.context.memory_context
