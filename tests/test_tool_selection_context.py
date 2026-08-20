from context_builder import ContextBuilder
from tools import Tool, add_numbers


def test_build_tool_selection_context():
    tools = [
        Tool(
            name="add_numbers",
            description="Add two numbers.",
            handler=add_numbers,
            parameters={
                "a": {
                    "type": "number",
                    "description": "The first number.",
                },
                "b": {
                    "type": "number",
                    "description": "The second number.",
                },
            },
        )
    ]

    brief = {
        "summary": "Calculate numbers",
    }

    snapshot = ContextBuilder().build_tool_selection_context(
        "task-1",
        brief,
        tools,
    )

    assert snapshot.task_id == "task-1"
    assert snapshot.context_type == "tool_selection"
    assert snapshot.data["task_brief"] == brief

    assert len(snapshot.data["available_tools"]) == 1

    assert (
        snapshot.data["available_tools"][0]["name"]
        == "add_numbers"
    )
