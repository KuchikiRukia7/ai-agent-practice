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

    context = ContextBuilder().build_tool_selection_context(
        brief,
        tools,
    )

    assert context["task_brief"] == brief

    assert len(context["available_tools"]) == 1

    assert (
        context["available_tools"][0]["name"]
        == "add_numbers"
    )