import json
from dataclasses import dataclass
from typing import Any
from tools import Tool
from collections.abc import Callable
from context_builder import ContextBuilder
from prompts import TOOL_SELECTION_SYSTEM_PROMPT

class ToolSelectionError(Exception):
    pass


@dataclass
class ToolSelection:
    action: str
    tool_name: str | None
    arguments: dict[str, Any]


def parse_tool_selection(raw_text: str) -> ToolSelection:
    try:
        data = json.loads(raw_text)

    except json.JSONDecodeError as error:
        raise ToolSelectionError(
            "Tool selection is not valid JSON."
        ) from error

    if not isinstance(data, dict):
        raise ToolSelectionError(
            "Tool selection must be a JSON object."
        )

    required_fields = {
        "action",
        "tool_name",
        "arguments",
    }

    actual_fields = set(data)

    missing_fields = required_fields - actual_fields

    if missing_fields:
        raise ToolSelectionError(
            f"Tool selection is missing required fields: "
            f"{sorted(missing_fields)}"
        )

    extra_fields = actual_fields - required_fields

    if extra_fields:
        raise ToolSelectionError(
            f"Tool selection has unexpected fields: "
            f"{sorted(extra_fields)}"
        )

    action = data["action"]
    tool_name = data["tool_name"]
    arguments = data["arguments"]

    if action not in {
        "call_tool",
        "generate_response",
    }:
        raise ToolSelectionError(
            f"Unsupported action: {action}"
        )

    if not isinstance(arguments, dict):
        raise ToolSelectionError(
            "arguments must be an object."
        )

    if action == "call_tool":
        if not isinstance(tool_name, str) or not tool_name:
            raise ToolSelectionError(
                "call_tool requires a tool_name."
            )

    if action == "generate_response":
        if tool_name is not None:
            raise ToolSelectionError(
                "generate_response requires tool_name to be null."
            )

    return ToolSelection(
        action=action,
        tool_name=tool_name,
        arguments=arguments,
    )

def build_tool_selection_user_prompt(
    context: dict[str, Any],
) -> str:
    return json.dumps(
        context,
        ensure_ascii=False,
        indent=2,
    )

def validate_tool_exists(
    selection: ToolSelection,
    tools: list[Tool],
) -> None:
    if selection.action != "call_tool":
        return

    available_names = {
        tool.name
        for tool in tools
    }

    if selection.tool_name not in available_names:
        raise ToolSelectionError(
            f"Unknown selected tool: {selection.tool_name}"
        )

def select_tool(
    task_id: str,
    task_brief: dict,
    tools: list[Tool],
    text_generator: Callable[[str, str], str],
    context_builder: ContextBuilder | None = None,
    selection_snapshot=None,
) -> ToolSelection:
    if selection_snapshot is None:
        if context_builder is None:
            context_builder = ContextBuilder()

        selection_snapshot = (
            context_builder.build_tool_selection_context(
                task_id,
                task_brief,
                tools,
            )
        )

    user_prompt = build_tool_selection_user_prompt(
        selection_snapshot.data,
    )

    raw_text = text_generator(
        TOOL_SELECTION_SYSTEM_PROMPT,
        user_prompt,
    )

    selection = parse_tool_selection(raw_text)

    validate_tool_exists(
        selection,
        tools,
    )

    return selection
