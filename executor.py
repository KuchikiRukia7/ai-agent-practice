from __future__ import annotations

from typing import TYPE_CHECKING, Any

from plan import Plan, PlanStatus
from plan_manager import PlanManager
from tools import Tool, ToolRegistry, ToolResult

if TYPE_CHECKING:
    from agent import AgentAction, AgentObservation


class Executor:
    """
    Execute steps inside a plan.
    """


    def __init__(
        self,
        plan_manager: PlanManager | None = None,
        tool_registry: ToolRegistry | None = None,
    ):
        self.plan_manager = (
            plan_manager
            or PlanManager()
        )
        self.tool_registry = tool_registry

    def list_tools(self) -> list[Tool]:
        """Expose available tools without exposing the registry to Agent."""
        if self.tool_registry is None:
            return []

        return self.tool_registry.list_tools()

    def has_available_tools(self) -> bool:
        """Return whether this Executor has a tool catalog configured."""
        return self.tool_registry is not None

    def execute_action(self, action: AgentAction) -> AgentObservation:
        """Execute a tool-call action and return an Agent observation."""
        from agent import ActionType, AgentObservation

        if action.action_type != ActionType.CALL_TOOL:
            return AgentObservation(
                ok=False,
                message="Executor can only execute tool-call actions.",
            )

        if self.tool_registry is None:
            return AgentObservation(
                ok=False,
                message=(
                    "Tool execution failed because no tool registry "
                    "is configured."
                ),
            )

        tool_name = action.payload["tool_name"]
        arguments = action.payload["arguments"]
        tool = self.tool_registry.get(tool_name)

        if tool is None:
            return AgentObservation(
                ok=False,
                message="Tool execution failed.",
                data=f"Unknown tool: {tool_name}",
            )

        if (
            tool.requires_confirmation
            and not action.payload.get("confirmed", False)
        ):
            return AgentObservation(
                ok=False,
                message="Tool execution requires confirmation.",
                data=tool_name,
                waiting_for_confirmation=True,
            )

        result = self.tool_registry.call(tool_name, arguments)

        if not result.ok:
            return AgentObservation(
                ok=False,
                message="Tool execution failed.",
                data=result.error,
            )

        return AgentObservation(
            ok=True,
            message="Tool execution succeeded.",
            data=str(result.data),
        )


    def execute_plan(
        self,
        plan: Plan,
    ) -> Plan:
        """
        Execute all steps in plan.
        """

        self.plan_manager.start_plan(
            plan
        )


        for step in plan.steps:

            result = self.execute_step(
                step
            )

            if result is not None and not result.ok:
                plan.status = PlanStatus.FAILED
                return plan


        self.plan_manager.complete_plan(
            plan
        )


        return plan



    def execute_step(
        self,
        step: Any,
    ) -> ToolResult | None:

        if (
            self.tool_registry is None
            or not step.tool_name
        ):
            self.plan_manager.complete_step(
                step
            )
            return None


        result = self.execute_tool(
            step
        )


        if result.ok:
            self.plan_manager.complete_step(
                step
            )


        return result

    def execute_tool(
        self,
        step: Any,
    ) -> ToolResult:
        """
        Execute tool required by step.
        """

        return self.tool_registry.call(
            step.tool_name,
            step.arguments,
        )
