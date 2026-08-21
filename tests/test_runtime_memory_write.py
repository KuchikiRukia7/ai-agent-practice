from runtime import AgentRuntime


class FakeMemoryManager:
    def __init__(self):
        self.saved = None

    def remember(self, value):
        self.saved = value
        return value


def test_runtime_saves_memory_after_execution():
    memory = FakeMemoryManager()

    runtime = AgentRuntime(
        agent=None,
        planner=None,
        executor=None,
        memory_manager=memory,
    )

    result = runtime.save_memory_from_input("test memory")

    assert result == "test memory"
    assert memory.saved == "test memory"
