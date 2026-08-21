from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4


class PlanStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"



@dataclass
class PlanStep:

    step_id: str

    description: str

    tool_name: str | None = None

    arguments: dict = field(
        default_factory=dict
    )

    status: PlanStatus = (
        PlanStatus.CREATED
    )


@dataclass
class Plan:
    """
    A structured execution plan.
    """

    goal: str
    plan_id: str = field(
        default_factory=lambda: uuid4().hex
    )

    steps: list[PlanStep] = field(
        default_factory=list
    )

    status: PlanStatus = PlanStatus.CREATED



    def add_step(
        self,
        description: str,
        tool_name: str | None = None,
        arguments: dict | None = None,
    ) -> PlanStep:
        """
        Add a new step into plan.
        """

        step = PlanStep(
            step_id=uuid4().hex,
            description=description,
            tool_name=tool_name,
            arguments=arguments or {},
        )

        self.steps.append(step)

        return step