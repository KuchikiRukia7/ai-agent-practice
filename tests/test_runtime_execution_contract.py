from agent import ActionType, Agent, AgentAction, create_task
from execution_contract import ExecutionRequestKind
from executor import Executor
from runtime import AgentRuntime
from runtime_protocols import ExecutionDispatcherProtocol
from tools import Tool, ToolRegistry, add_numbers


def make_task():
    return create_task(
        {
            "summary": "Calculate a result.",
            "deliverable": "A number.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )


def make_registry():
    registry = ToolRegistry()
    registry.register(
        Tool(
            name="add_numbers",
            description="Add two numbers.",
            handler=add_numbers,
            parameters={
                "a": {"type": "number", "required": True},
                "b": {"type": "number", "required": True},
            },
        )
    )
    return registry


class RecordingRuntime(AgentRuntime):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.requests = []

    def execute_request(self, request):
        self.requests.append(request)
        return super().execute_request(request)


def test_runtime_action_flow_uses_normalized_execution_boundary():
    runtime = RecordingRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(tool_registry=make_registry()),
    )
    task = make_task()
    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {"a": 12, "b": 8},
        },
    )

    runtime.run_action(task, action)

    assert runtime.requests[0].kind == ExecutionRequestKind.ACTION
    assert task.final_output == "20"


class LegacyAgent:
    def decide(self, task):
        return True


class FakePlanner:
    def create_plan(self, task):
        return "plan"


class FakePlanExecutor:
    def execute(self, plan):
        return "plan result"


def test_runtime_plan_flow_uses_the_same_execution_boundary():
    runtime = RecordingRuntime(
        agent=LegacyAgent(),
        planner=FakePlanner(),
        executor=FakePlanExecutor(),
    )
    task = make_task()

    result = runtime.run(task)

    assert runtime.requests[0].kind == ExecutionRequestKind.PLAN
    assert result.final_output == "plan result"


def test_runtime_exposes_the_execution_dispatcher_protocol():
    runtime = AgentRuntime(
        agent=Agent(),
        planner=None,
        executor=Executor(),
    )

    assert isinstance(runtime, ExecutionDispatcherProtocol)
