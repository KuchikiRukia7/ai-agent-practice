from planner import Planner
from task_brief import TaskBrief



def test_create_agent_plan():

    planner = Planner()


    task = TaskBrief(
        description="Build an Agent"
    )


    plan = planner.create_plan(
        task
    )


    assert (
        plan.goal
        ==
        "Build an Agent"
    )


    assert len(plan.steps) == 3


    assert (
        plan.steps[0].description
        ==
        "Design Agent architecture"
    )



def test_create_general_plan():

    planner = Planner()


    task = TaskBrief(
        description="Write a report"
    )


    plan = planner.create_plan(
        task
    )


    assert len(plan.steps) == 2


    assert (
        plan.steps[0].description
        ==
        "Analyze task requirements"
    )