from agent import create_task
from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from runtime import AgentRuntime


class MemoryAwareAgent:
    def __init__(self):
        self.memory_context_seen = None

    def decide(self, task):
        self.memory_context_seen = task.context.memory_context
        return False


def test_runtime_loads_memory_context():
    manager = MemoryManager(
        MemoryStore(),
        MemoryPolicy(),
    )

    manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )

    runtime = AgentRuntime(
        agent=None,
        planner=None,
        executor=None,
        memory_manager=manager,
    )

    assert runtime.load_memory_context() == {
        "language": "我喜欢Python",
    }


def test_runtime_passes_memory_context_before_agent_decision():
    manager = MemoryManager(
        MemoryStore(),
        MemoryPolicy(),
    )
    manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )

    task = create_task(
        {
            "summary": "Write code",
            "deliverable": "A Python script",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    agent = MemoryAwareAgent()
    runtime = AgentRuntime(
        agent=agent,
        planner=None,
        executor=None,
        memory_manager=manager,
    )

    result = runtime.run(task)

    assert result is task
    assert result.context.memory_context == {
        "language": "我喜欢Python",
    }
    assert agent.memory_context_seen == {
        "language": "我喜欢Python",
    }
