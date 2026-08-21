from runtime import AgentRuntime


class FakeAgent:

    def decide(self, task):
        return True


class FakePlanner:

    def create_plan(self, task):
        return "fake_plan"


class FakeExecutor:

    def execute(self, plan):
        return "executed"


def test_runtime_runs_pipeline():

    runtime = AgentRuntime(
        agent=FakeAgent(),
        planner=FakePlanner(),
        executor=FakeExecutor(),
    )

    result = runtime.run("task")

    assert result == "executed"


def test_runtime_creates_plan_through_planner():
    runtime = AgentRuntime(
        agent=FakeAgent(),
        planner=FakePlanner(),
        executor=FakeExecutor(),
    )

    result = runtime.create_plan("task")

    assert result == "fake_plan"


def test_runtime_returns_no_plan_without_planner():
    runtime = AgentRuntime(
        agent=FakeAgent(),
        planner=None,
        executor=FakeExecutor(),
    )

    assert runtime.create_plan("task") is None
