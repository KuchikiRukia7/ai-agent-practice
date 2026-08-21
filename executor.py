from plan import Plan, PlanStatus
from plan_manager import PlanManager
from tools import ToolRegistry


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
        step,
    ):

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
        step,
    ):
        """
        Execute tool required by step.
        """

        return self.tool_registry.call(
            step.tool_name,
            step.arguments,
        )
