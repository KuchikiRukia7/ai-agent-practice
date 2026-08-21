from plan import Plan
from task_brief import TaskBrief


class Planner:
    """
    Generate execution plans from tasks.
    """


    def create_plan(
        self,
        task: TaskBrief,
    ) -> Plan:
        """
        Create a plan based on task.
        """

        plan = Plan(
            goal=task.description
        )


        description = task.description.lower()


        if "agent" in description:

            plan.add_step(
                "Design Agent architecture"
            )

            plan.add_step(
                "Implement Agent components"
            )

            plan.add_step(
                "Run tests"
            )


        else:

            plan.add_step(
                "Analyze task requirements"
            )

            plan.add_step(
                "Execute task"
            )


        return plan