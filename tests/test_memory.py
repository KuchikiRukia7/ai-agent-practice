from memory import MemoryItem, MemoryStore


def test_create_memory_item():

    memory = MemoryItem(
        key="language",
        value="Python",
        memory_type="preference",
        source="user",
    )

    assert memory.key == "language"
    assert memory.value == "Python"
    assert memory.memory_type == "preference"
    assert memory.source == "user"



def test_save_memory():

    store = MemoryStore()

    memory = MemoryItem(
        key="language",
        value="Python",
        memory_type="preference",
        source="user",
    )

    store.save(memory)

    memories = store.all()

    assert len(memories) == 1
    assert memories[0].value == "Python"



def test_get_memory():

    store = MemoryStore()

    memory = MemoryItem(
        key="language",
        value="Python",
        memory_type="preference",
        source="user",
    )

    store.save(memory)

    result = store.get("language")

    assert result is not None
    assert result.value == "Python"



def test_get_unknown_memory():

    store = MemoryStore()

    result = store.get("unknown")

    assert result is None