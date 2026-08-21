from plan import PlanStatus
from plan_manager import PlanManager



def test_create_plan():

    manager = PlanManager()


    plan = manager.create_plan(
        "Build Agent"
    )


    assert plan.goal == (
        "Build Agent"
    )


    assert plan.status == (
        PlanStatus.CREATED
    )



def test_start_plan():

    manager = PlanManager()


    plan = manager.create_plan(
        "Build Agent"
    )


    manager.start_plan(
        plan
    )


    assert plan.status == (
        PlanStatus.RUNNING
    )



def test_add_and_complete_step():

    manager = PlanManager()


    plan = manager.create_plan(
        "Build Agent"
    )


    step = manager.add_step(
        plan,
        "Create Tool"
    )


    manager.complete_step(
        step
    )


    assert step.status == (
        PlanStatus.COMPLETED
    )



def test_complete_plan():

    manager = PlanManager()


    plan = manager.create_plan(
        "Build Agent"
    )


    manager.complete_plan(
        plan
    )


    assert plan.status == (
        PlanStatus.COMPLETED
    )