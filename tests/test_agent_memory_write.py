from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from runtime import AgentRuntime


def make_runtime(manager):
    return AgentRuntime(
        agent=None,
        planner=None,
        executor=None,
        memory_manager=manager,
    )


def test_runtime_write_memory():
    store = MemoryStore()
    manager = MemoryManager(
        store,
        MemoryPolicy(),
    )

    result = make_runtime(manager).save_memory_from_input(
        "我的项目是海上风机研究"
    )

    assert result is True
    memory = store.get("user_information")
    assert memory is not None
    assert memory.value == "我的项目是海上风机研究"


def test_runtime_ignore_normal_message():
    store = MemoryStore()
    manager = MemoryManager(
        store,
        MemoryPolicy(),
    )

    result = make_runtime(manager).save_memory_from_input(
        "你好"
    )

    assert result is False
    assert store.get("user_information") is None
