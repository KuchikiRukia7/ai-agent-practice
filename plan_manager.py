from plan import Plan, PlanStatus, PlanStep


class PlanManager:
    """
    Manage plan lifecycle and step execution state.
    """

    def create_plan(
        self,
        goal: str,
    ) -> Plan:
        """
        Create a new plan.
        """

        return Plan(
            goal=goal
        )


    def add_step(
        self,
        plan: Plan,
        description: str,
        tool_name: str | None = None,
        arguments: dict | None = None,
    ) -> PlanStep:
        """
        Add a step to plan.
        """

        return plan.add_step(
            description,
            tool_name=tool_name,
            arguments=arguments,
        )


    def start_plan(
        self,
        plan: Plan,
    ) -> None:
        """
        Start plan execution.
        """

        plan.status = (
            PlanStatus.RUNNING
        )


    def complete_step(
        self,
        step: PlanStep,
    ) -> None:
        """
        Mark one step as completed.
        """

        step.status = (
            PlanStatus.COMPLETED
        )


    def complete_plan(
        self,
        plan: Plan,
    ) -> None:
        """
        Mark whole plan completed.
        """

        plan.status = (
            PlanStatus.COMPLETED
        )
