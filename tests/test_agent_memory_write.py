from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy
from agent import Agent



def test_agent_write_memory():

    store = MemoryStore()

    policy = MemoryPolicy()

    manager = MemoryManager(
        store,
        policy
    )


    agent = Agent(
        memory_manager=manager
    )


    result = agent.save_memory_from_input(
        "我的项目是海上风机研究"
    )


    assert result is True


    memory = store.get(
        "user_information"
    )


    assert memory is not None

    assert (
        memory.value
        ==
        "我的项目是海上风机研究"
    )



def test_agent_ignore_normal_message():

    store = MemoryStore()

    policy = MemoryPolicy()

    manager = MemoryManager(
        store,
        policy
    )


    agent = Agent(
        memory_manager=manager
    )


    result = agent.save_memory_from_input(
        "你好"
    )


    assert result is False


    memory = store.get(
        "user_information"
    )


    assert memory is None