from dataclasses import dataclass , field
from typing import Any, Callable


@dataclass
class ToolResult:
    ok: bool
    data: Any = None
    error: str | None = None


@dataclass
class Tool:
    name: str
    description: str
    handler: Callable[..., Any]
    parameters: dict[str, dict[str, Any]] = field(
        default_factory=dict
    )
    requires_confirmation: bool = False
    def run(self, arguments: dict) -> ToolResult:
        validation_error = self.validate_arguments(
            arguments
        )

        if validation_error is not None:
            return ToolResult(
                ok=False,
                error=validation_error,
            )

        try:
            result = self.handler(**arguments)

        except (TypeError, ValueError) as error:
            return ToolResult(
                ok=False,
                error=str(error),
            )

        return ToolResult(
            ok=True,
            data=result,
        )

    def to_schema(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }

    def validate_arguments(
        self,
        arguments: dict,
    ) -> str | None:
        allowed_arguments = set(self.parameters)
        provided_arguments = set(arguments)

        extra_arguments = (
            provided_arguments - allowed_arguments
        )

        if extra_arguments:
            return (
                "Unexpected tool arguments: "
                f"{sorted(extra_arguments)}"
            )

        for name, schema in self.parameters.items():
            required = schema.get("required", False)

            if required and name not in arguments:
                return f"Missing required argument: {name}"

            if name not in arguments:
                continue

            expected_type = schema.get("type")
            value = arguments[name]

            if expected_type == "number":
                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                ):
                    return (
                        f"Argument '{name}' must be a number."
                    )

            elif expected_type == "string":
                if not isinstance(value, str):
                    return (
                        f"Argument '{name}' must be a string."
                    )

            elif expected_type == "integer":
                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                ):
                    return (
                        f"Argument '{name}' must be an integer."
                    )

            elif expected_type == "boolean":
                if not isinstance(value, bool):
                    return (
                        f"Argument '{name}' must be a boolean."
                    )

            else:
                return (
                    "Unsupported parameter type "
                    f"for '{name}': {expected_type}"
                )

        return None

class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def list_tools(self) -> list[Tool]:
        return list(self._tools.values())

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(
                f"Tool already registered: {tool.name}"
            )

        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def call(
        self,
        name: str,
        arguments: dict,
    ) -> ToolResult:
        tool = self.get(name)

        if tool is None:
            return ToolResult(
                ok=False,
                error=f"Unknown tool: {name}",
            )

        return tool.run(arguments)


def add_numbers(a: int | float, b: int | float) -> int | float:
    if isinstance(a, bool) or not isinstance(a, (int, float)):
        raise ValueError("a must be a number.")

    if isinstance(b, bool) or not isinstance(b, (int, float)):
        raise ValueError("b must be a number.")

    return a + b

def create_default_tool_registry() -> ToolRegistry:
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