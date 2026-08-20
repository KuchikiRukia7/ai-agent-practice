from context_builder import ContextBuilder


def test_build_execution_context_contains_task_brief():
    brief = {
        "summary": "Write report",
    }

    context = ContextBuilder().build_execution_context(
        brief
    )

    assert context == {
        "task_brief": brief
    }