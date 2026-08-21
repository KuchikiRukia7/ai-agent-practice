from executor import Executor
from plan import PlanStatus
from plan_manager import PlanManager



def test_execute_plan():

    manager = PlanManager()

    executor = Executor(
        manager
    )


    plan = manager.create_plan(
        "Build Agent"
    )


    manager.add_step(
        plan,
        "Create Tool"
    )


    manager.add_step(
        plan,
        "Write Tests"
    )


    result = executor.execute_plan(
        plan
    )


    assert result.status == (
        PlanStatus.COMPLETED
    )


    assert (
        result.steps[0].status
        ==
        PlanStatus.COMPLETED
    )


    assert (
        result.steps[1].status
        ==
        PlanStatus.COMPLETED
    )