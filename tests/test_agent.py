from llm import LLMError
from tools import Tool, ToolRegistry, add_numbers

from agent import (
    ActionType,
    AgentAction,
    Agent,
    DecisionType,
    TaskStatus,
    create_task,
)

def create_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="add_numbers",
            description="Add two numbers.",
            handler=add_numbers,
            parameters={
                "a": {
                    "type": "number",
                    "description": "The first number.",
                    "required": True,
                },
                "b": {
                    "type": "number",
                    "description": "The second number.",
                    "required": True,
                },
            },
        )
    )

    return registry

def fake_text_generator(system_prompt, user_prompt):
    return "Generated task result."

def make_brief(missing_information=None):
    if missing_information is None:
        missing_information = []

    return {
        "summary": "Prepare a meeting notice.",
        "deliverable": "A meeting notice.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": missing_information,
    }


def test_create_task_has_id_and_created_status():
    task = create_task(make_brief())

    assert task.task_id
    assert task.status == TaskStatus.CREATED


def test_agent_completes_task_when_information_is_complete():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "Generated task result."

def test_agent_waits_when_information_is_missing():
    task = create_task(
        make_brief(
            missing_information=[
                "Meeting date",
                "Meeting location",
            ]
        )
    )
    agent = Agent()

    result = agent.run(task)

    assert result.status == TaskStatus.WAITING_FOR_INPUT

def test_agent_records_execution_lifecycle():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    assert (
        result.decision.decision_type
        == DecisionType.PROCEED
    )

    assert (
        result.action.action_type
        == ActionType.GENERATE_RESPONSE
    )

    assert result.observation.ok is True
    assert result.observation.data == "Generated task result."
    assert result.status == TaskStatus.COMPLETED


def test_agent_records_request_input_action_when_information_is_missing():
    task = create_task(
        make_brief(
            missing_information=[
                "Loan amount",
                "Interest rate",
            ]
        )
    )
    agent = Agent()

    result = agent.run(task)

    assert (
        result.decision.decision_type
        == DecisionType.WAIT_FOR_INPUT
    )

    assert (
        result.action.action_type
        == ActionType.REQUEST_INPUT
    )

    assert result.action.payload["missing_information"] == [
        "Loan amount",
        "Interest rate",
    ]

    assert result.observation.ok is True

def empty_text_generator(system_prompt, user_prompt):
    return ""


def test_agent_fails_when_execution_produces_empty_output():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=empty_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.FAILED
    assert result.final_output == ""
    assert result.error == (
        "Task execution produced no final output."
    )
    assert result.trace[-1].event_type == "task_failed"


def test_completed_task_records_trace_events():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_completed",
    ]


def test_waiting_task_records_trace_events():
    task = create_task(
        make_brief(
            missing_information=[
                "Loan amount",
            ]
        )
    )

    agent = Agent(
        text_generator=fake_text_generator
    )

    result = agent.run(task)

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "observation_received",
        "task_waiting_for_input",
    ]

def failing_text_generator(system_prompt, user_prompt):
    raise LLMError("Simulated LLM failure.")

def test_agent_records_llm_failure():
    task = create_task(make_brief())

    agent = Agent(
        text_generator=failing_text_generator
    )

    result = agent.run(task)

    assert result.status == TaskStatus.FAILED

    assert result.error == "Simulated LLM failure."

    assert result.observation.ok is False

    assert result.observation.message == (
        "Task execution failed."
    )

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "task_started",
        "decision_made",
        "action_selected",
        "task_failed",
    ]

def test_agent_can_execute_tool_action():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Add two numbers.",
            "deliverable": "The sum.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8,
            },
        },
    )

    observation = agent.execute_action(
        task,
        action,
    )

    assert observation.ok is True
    assert observation.message == "Tool execution succeeded."
    assert observation.data == "20"

def test_agent_observes_unknown_tool_failure():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Use a tool.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "missing_tool",
            "arguments": {},
        },
    )

    observation = agent.execute_action(
        task,
        action,
    )

    assert observation.ok is False
    assert observation.message == "Tool execution failed."
    assert observation.data == "Unknown tool: missing_tool"

def test_agent_reports_missing_tool_registry():
    agent = Agent()

    task = create_task(
        {
            "summary": "Use a tool.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8,
            },
        },
    )

    observation = agent.execute_action(
        task,
        action,
    )

    assert observation.ok is False
    assert observation.message == (
        "Tool execution failed because no tool registry is configured."
    )

def test_agent_completes_tool_action():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Add two numbers.",
            "deliverable": "The sum.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8,
            },
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "20"
    assert result.observation is not None
    assert result.observation.ok is True

def test_agent_fails_when_tool_execution_fails():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Use a missing tool.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "missing_tool",
            "arguments": {},
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    assert result.status == TaskStatus.FAILED
    assert result.error == "Unknown tool: missing_tool"
    assert result.observation is not None
    assert result.observation.ok is False

def test_tool_action_records_lifecycle_trace():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Add two numbers.",
            "deliverable": "The sum.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8,
            },
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "action_selected",
        "observation_received",
        "task_completed",
    ]

def test_agent_run_can_select_and_execute_tool():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return """
        {
            "action": "call_tool",
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8
            }
        }
        """

    registry = create_tool_registry()

    agent = Agent(
        text_generator=fake_text_generator,
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Calculate 12 plus 8.",
            "deliverable": "The result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    result = agent.run(task)

    assert result.action is not None
    assert result.action.action_type == ActionType.CALL_TOOL
    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "20"
    assert result.observation is not None
    assert result.observation.ok is True

def test_agent_run_fails_on_invalid_tool_selection():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return "not valid json"

    registry = create_tool_registry()

    agent = Agent(
        text_generator=fake_text_generator,
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Calculate something.",
            "deliverable": "A result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    result = agent.run(task)

    assert result.status == TaskStatus.FAILED
    assert result.error is not None
    assert result.observation is not None
    assert result.observation.ok is False

def test_agent_run_can_choose_generate_response():
    def fake_text_generator(
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        if "tool-selection component" in system_prompt:
            return """
            {
                "action": "generate_response",
                "tool_name": null,
                "arguments": {}
            }
            """

        return "Welcome to the team!"

    registry = create_tool_registry()

    agent = Agent(
        text_generator=fake_text_generator,
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Write a welcome message.",
            "deliverable": "A welcome message.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    result = agent.run(task)

    assert result.action is not None
    assert (
        result.action.action_type
        == ActionType.GENERATE_RESPONSE
    )
    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "Welcome to the team!"

def test_sensitive_tool_waits_for_confirmation():
    executed = False

    def sensitive_operation(value: str) -> str:
        nonlocal executed
        executed = True
        return f"Executed: {value}"

    registry = ToolRegistry()

    registry.register(
        Tool(
            name="sensitive_operation",
            description="Perform a sensitive operation.",
            handler=sensitive_operation,
            parameters={
                "value": {
                    "type": "string",
                    "description": "Value to process.",
                    "required": True,
                },
            },
            requires_confirmation=True,
        )
    )

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Perform a sensitive operation.",
            "deliverable": "The result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "sensitive_operation",
            "arguments": {
                "value": "test",
            },
            "confirmed": False,
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    assert (
        result.status
        == TaskStatus.WAITING_FOR_CONFIRMATION
    )

    assert result.observation is not None
    assert result.observation.ok is False

    assert (
        result.observation.message
        == "Tool execution requires confirmation."
    )

    assert executed is False

def test_sensitive_tool_executes_after_confirmation():
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="sensitive_operation",
            description="Perform a sensitive operation.",
            handler=lambda value: f"Executed: {value}",
            parameters={
                "value": {
                    "type": "string",
                    "description": "Value to process.",
                    "required": True,
                },
            },
            requires_confirmation=True,
        )
    )

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Perform a sensitive operation.",
            "deliverable": "The result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "sensitive_operation",
            "arguments": {
                "value": "test",
            },
            "confirmed": True,
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "Executed: test"

def test_non_sensitive_tool_does_not_require_confirmation():
    registry = create_tool_registry()

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Add two numbers.",
            "deliverable": "The sum.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "add_numbers",
            "arguments": {
                "a": 12,
                "b": 8,
            },
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    assert result.status == TaskStatus.COMPLETED
    assert result.final_output == "20"

def test_confirmation_wait_trace_order():
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="sensitive_operation",
            description="Perform a sensitive operation.",
            handler=lambda value: f"Executed: {value}",
            parameters={
                "value": {
                    "type": "string",
                    "description": "Value to process.",
                    "required": True,
                },
            },
            requires_confirmation=True,
        )
    )

    agent = Agent(
        tool_registry=registry,
    )

    task = create_task(
        {
            "summary": "Perform a sensitive operation.",
            "deliverable": "The result.",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    action = AgentAction(
        action_type=ActionType.CALL_TOOL,
        payload={
            "tool_name": "sensitive_operation",
            "arguments": {
                "value": "test",
            },
            "confirmed": False,
        },
    )

    result = agent.run_action(
        task,
        action,
    )

    event_types = [
        event.event_type
        for event in result.trace
    ]

    assert event_types == [
        "action_selected",
        "observation_received",
        "task_waiting_for_confirmation",
    ]