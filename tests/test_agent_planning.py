from planner import Planner
from runtime import AgentRuntime
from task_brief import TaskBrief



def test_agent_creates_plan():

    planner = Planner()


    runtime = AgentRuntime(
        agent=None,
        planner=planner,
        executor=None,
    )


    task = TaskBrief(
        description="Build an Agent"
    )


    plan = runtime.create_plan(
        task
    )


    assert plan is not None


    assert (
        plan.goal
        ==
        "Build an Agent"
    )


    assert len(plan.steps) == 3
