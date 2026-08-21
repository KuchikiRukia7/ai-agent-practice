from agent import Agent
from planner import Planner
from task_brief import TaskBrief



def test_agent_creates_plan():

    planner = Planner()


    agent = Agent(
        planner=planner
    )


    task = TaskBrief(
        description="Build an Agent"
    )


    plan = agent.create_plan(
        task
    )


    assert plan is not None


    assert (
        plan.goal
        ==
        "Build an Agent"
    )


    assert len(plan.steps) == 3