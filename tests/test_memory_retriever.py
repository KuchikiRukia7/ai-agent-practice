from memory import MemoryItem, MemoryStore
from memory_retriever import MemoryRetriever



def test_retrieve_related_memory():

    store = MemoryStore()


    store.save(
        MemoryItem(
            key="language",
            value="Python",
            memory_type="preference",
            source="user",
        )
    )


    retriever = MemoryRetriever(
        store
    )


    result = retriever.retrieve(
        "language"
    )


    assert result["language"] == "Python"



def test_ignore_unrelated_memory():

    store = MemoryStore()


    store.save(
        MemoryItem(
            key="food",
            value="pizza",
            memory_type="preference",
            source="user",
        )
    )


    retriever = MemoryRetriever(
        store
    )


    result = retriever.retrieve(
        "language"
    )


    assert result == {}