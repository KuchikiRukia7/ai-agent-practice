from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy



def test_remember_valid_memory():

    store = MemoryStore()
    policy = MemoryPolicy()

    manager = MemoryManager(
        store,
        policy,
    )


    result = manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )


    assert result is True

    memory = store.get("language")

    assert memory is not None
    assert memory.value == "我喜欢Python"



def test_remember_invalid_memory():

    store = MemoryStore()
    policy = MemoryPolicy()

    manager = MemoryManager(
        store,
        policy,
    )


    result = manager.remember(
        key="greeting",
        value="你好",
        memory_type="unknown",
        source="user",
    )


    assert result is False

    memory = store.get("greeting")

    assert memory is None



def test_retrieve_memory():

    store = MemoryStore()
    policy = MemoryPolicy()

    manager = MemoryManager(
        store,
        policy,
    )


    manager.remember(
        key="project",
        value="我的项目是海上风机研究",
        memory_type="project",
        source="user",
    )


    memory = manager.retrieve("project")


    assert memory is not None
    assert memory.value == "我的项目是海上风机研究"