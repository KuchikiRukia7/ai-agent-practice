from plan import (
    Plan,
    PlanStep,
    PlanStatus,
)



def test_create_plan():

    plan = Plan(
        goal="Build an Agent"
    )


    assert plan.goal == "Build an Agent"

    assert plan.status == (
        PlanStatus.CREATED
    )

    assert len(plan.steps) == 0



def test_add_plan_step():

    plan = Plan(
        goal="Build an Agent"
    )


    step = plan.add_step(
        "Design Tool System"
    )


    assert isinstance(
        step,
        PlanStep
    )


    assert len(plan.steps) == 1


    assert (
        plan.steps[0].description
        ==
        "Design Tool System"
    )



def test_step_default_status():

    plan = Plan(
        goal="Test"
    )


    step = plan.add_step(
        "Write tests"
    )


    assert (
        step.status
        ==
        PlanStatus.CREATED
    )