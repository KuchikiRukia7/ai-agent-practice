import pytest
from tools import Tool, ToolRegistry, add_numbers

def create_add_tool() -> Tool:
    return Tool(
        name="add_numbers",
        description="Add two numbers.",
        handler=add_numbers,
        parameters={
            "a": {
                "type": "number",
                "description": "The first number.",
                "required": True,
            },
            "b": {
                "type": "number",
                "description": "The second number.",
                "required": True,
            },
        },
    )


def create_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="add_numbers",
            description="Add two numbers.",
            handler=add_numbers,
            parameters={
                "a": {
                    "type": "number",
                    "description": "The first number.",
                    "required": True,
                },
                "b": {
                    "type": "number",
                    "description": "The second number.",
                    "required": True,
                },
            },
        )
    )

    return registry

def test_registry_can_find_registered_tool():
    registry = create_registry()

    tool = registry.get("add_numbers")

    assert tool is not None
    assert tool.name == "add_numbers"


def test_registry_can_execute_tool():
    registry = create_registry()

    result = registry.call(
        "add_numbers",
        {
            "a": 12,
            "b": 8,
        },
    )

    assert result.ok is True
    assert result.data == 20
    assert result.error is None


def test_unknown_tool_returns_failure_result():
    registry = create_registry()

    result = registry.call(
        "missing_tool",
        {},
    )

    assert result.ok is False
    assert result.data is None
    assert result.error == "Unknown tool: missing_tool"


def test_invalid_tool_arguments_return_failure_result():
    registry = create_registry()

    result = registry.call(
        "add_numbers",
        {
            "a": "12",
            "b": 8,
        },
    )

    assert result.ok is False
    assert result.data is None
    assert result.error == (
        "Argument 'a' must be a number."
    )

def test_duplicate_tool_name_is_rejected():
    registry = create_registry()

    with pytest.raises(
        ValueError,
        match="Tool already registered: add_numbers",
    ):
        registry.register(
            Tool(
                name="add_numbers",
                description="Another tool.",
                handler=add_numbers,
            )
        )

def test_tool_rejects_missing_required_argument():
    tool = create_add_tool()

    result = tool.run(
        {
            "a": 12,
        }
    )

    assert result.ok is False
    assert result.error == (
        "Missing required argument: b"
    )

def test_tool_rejects_unexpected_argument():
    tool = create_add_tool()

    result = tool.run(
        {
            "a": 12,
            "b": 8,
            "c": 5,
        }
    )

    assert result.ok is False
    assert "Unexpected tool arguments" in result.error

def test_tool_rejects_wrong_argument_type():
    tool = create_add_tool()

    result = tool.run(
        {
            "a": "12",
            "b": 8,
        }
    )

    assert result.ok is False
    assert result.error == (
        "Argument 'a' must be a number."
    )

def test_tool_exposes_schema():
    tool = create_add_tool()

    schema = tool.to_schema()

    assert schema["name"] == "add_numbers"
    assert schema["parameters"]["a"]["type"] == "number"
    assert schema["parameters"]["b"]["required"] is True