from memory import MemoryItem, MemoryStore
from memory_retriever import MemoryRetriever
from context_builder import ContextBuilder
from agent_context import AgentContext



def test_memory_augmented_context_pipeline():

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


    builder = ContextBuilder(
        memory_retriever=retriever
    )


    context = AgentContext(
        task_brief={
            "language":"language"
        }
    )


    result = builder.build_execution_context(
        "task-memory-context",
        context
    )


    assert (
        result.data["memory_context"]["language"]
        ==
        "Python"
    )
