from executor import Executor
from plan_manager import PlanManager
from plan import PlanStatus
from tools import create_default_tool_registry


def test_executor_calls_tool():

    registry = create_default_tool_registry()

    manager = PlanManager()

    executor = Executor(
        plan_manager=manager,
        tool_registry=registry,
    )


    plan = manager.create_plan(
        "calculate"
    )


    manager.add_step(
        plan,
        description="calculate numbers",
        tool_name="add_numbers",
        arguments={
            "a": 12,
            "b": 8,
        },
    )


    result = executor.execute_plan(
        plan
    )


    assert result.status == PlanStatus.COMPLETED
    assert plan.steps[0].status == PlanStatus.COMPLETED
