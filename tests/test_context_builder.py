from context_builder import ContextBuilder


def test_build_execution_context_contains_task_brief():
    brief = {
        "summary": "Write report",
    }

    snapshot = ContextBuilder().build_execution_context(
        "task-1",
        brief,
    )

    assert snapshot.task_id == "task-1"
    assert snapshot.context_type == "execution"
    assert snapshot.data == {"task_brief": brief}
