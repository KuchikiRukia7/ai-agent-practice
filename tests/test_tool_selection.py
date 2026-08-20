import pytest
from tools import Tool, add_numbers

from tool_selection import (
    select_tool,
    ToolSelection,
    ToolSelectionError
)

from tool_selection import (
    ToolSelectionError,
    parse_tool_selection,
)


def test_parse_call_tool_selection():
    raw_text = """
    {
        "action": "call_tool",
        "tool_name": "add_numbers",
        "arguments": {
            "a": 12,
            "b": 8
        }
    }
    """

    selection = parse_tool_selection(raw_text)

    assert selection.action == "call_tool"
    assert selection.tool_name == "add_numbers"
    assert selection.arguments == {
        "a": 12,
        "b": 8,
    }


def test_parse_generate_response_selection():
    raw_text = """
    {
        "action": "generate_response",
        "tool_name": null,
        "arguments": {}
    }
    """

    selection = parse_tool_selection(raw_text)

    assert selection.action == "generate_response"
    assert selection.tool_name is None
    assert selection.arguments == {}


def test_reject_invalid_json():
    with pytest.raises(
        ToolSelectionError,
        match="Tool selection is not valid JSON",
    ):
        parse_tool_selection(
            "this is not json"
        )


def test_reject_unknown_action():
    raw_text = """
    {
        "action": "delete_everything",
        "tool_name": null,
        "arguments": {}
    }
    """

    with pytest.raises(
        ToolSelectionError,
        match="Unsupported action",
    ):
        parse_tool_selection(raw_text)


def test_call_tool_requires_tool_name():
    raw_text = """
    {
        "action": "call_tool",
        "tool_name": null,
        "arguments": {
            "a": 12,
            "b": 8
        }
    }
    """

    with pytest.raises(
        ToolSelectionError,
        match="call_tool requires a tool_name",
    ):
        parse_tool_selection(raw_text)


def test_arguments_must_be_object():
    raw_text = """
    {
        "action": "call_tool",
        "tool_name": "add_numbers",
        "arguments": [12, 8]
    }
    """

    with pytest.raises(
        ToolSelectionError,
        match="arguments must be an object",
    ):
        parse_tool_selection(raw_text)

def test_select_tool_uses_text_generator_and_parses_result():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return """
        {
            "action": "call_tool",
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8
            }
        }
        """

    tools = [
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
    ]

    task_brief = {
        "summary": "Calculate 12 plus 8.",
        "deliverable": "The result.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }

    selection = select_tool(
        "task-1",
        task_brief,
        tools,
        fake_text_generator,
    )

    assert selection.action == "call_tool"
    assert selection.tool_name == "add_numbers"
    assert selection.arguments == {
        "a": 12,
        "b": 8,
    }

def test_select_tool_can_choose_generate_response():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return """
        {
            "action": "generate_response",
            "tool_name": null,
            "arguments": {}
        }
        """

    tools = [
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
    ]

    task_brief = {
        "summary": "Write a short welcome message.",
        "deliverable": "A welcome message.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }

    selection = select_tool(
        "task-1",
        task_brief,
        tools,
        fake_text_generator,
    )

    assert selection.action == "generate_response"
    assert selection.tool_name is None
    assert selection.arguments == {}



def test_select_tool_rejects_unavailable_tool():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return """
        {
            "action": "call_tool",
            "tool_name": "delete_everything",
            "arguments": {}
        }
        """

    tools = [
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
    ]

    task_brief = {
        "summary": "Do something.",
        "deliverable": "A result.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }

    with pytest.raises(
        ToolSelectionError,
        match="Unknown selected tool",
    ):
        select_tool(
            "task-1",
            task_brief,
            tools,
            fake_text_generator,
        )
