import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable
from uuid import uuid4
from datetime import datetime, timezone
from agent_context import AgentContext
from context_builder import ContextBuilder
from tools import ToolRegistry
from llm import LLMError, generate_text
from prompts import TASK_EXECUTION_SYSTEM_PROMPT
from memory_manager import MemoryManager
from planner import Planner


from tool_selection import (
    ToolSelectionError,
    select_tool,
)


class TaskStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    WAITING_FOR_INPUT = "waiting_for_input"
    WAITING_FOR_CONFIRMATION = "waiting_for_confirmation"
    READY = "ready"
    COMPLETED = "completed"
    FAILED = "failed"

class DecisionType(str, Enum):
    WAIT_FOR_INPUT = "wait_for_input"
    PROCEED = "proceed"


class ActionType(str, Enum):
    REQUEST_INPUT = "request_input"
    GENERATE_RESPONSE = "generate_response"
    CALL_TOOL = "call_tool"

@dataclass
class TraceEvent:
    event_type: str
    message: str
    timestamp: str

@dataclass
class AgentDecision:
    decision_type: DecisionType
    reason: str


@dataclass
class AgentAction:
    action_type: ActionType
    payload: dict


@dataclass
class AgentObservation:
    ok: bool
    message: str
    data: str | None = None


@dataclass
class AgentState:
    """Mutable facts produced during one task lifecycle."""

    status: TaskStatus = TaskStatus.CREATED
    error: str | None = None
    decision: AgentDecision | None = None
    action: AgentAction | None = None
    observation: AgentObservation | None = None
    final_output: str | None = None
    trace: list[TraceEvent] = field(default_factory=list)


@dataclass
class AgentTask:
    """Task identity plus its Context and mutable State."""

    task_id: str
    context: AgentContext
    state: AgentState = field(default_factory=AgentState)

    @property
    def brief(self) -> dict[str, Any]:
        return self.context.task_brief

    @property
    def status(self) -> TaskStatus:
        return self.state.status

    @status.setter
    def status(self, value: TaskStatus) -> None:
        self.state.status = value

    @property
    def error(self) -> str | None:
        return self.state.error

    @error.setter
    def error(self, value: str | None) -> None:
        self.state.error = value

    @property
    def decision(self) -> AgentDecision | None:
        return self.state.decision

    @decision.setter
    def decision(self, value: AgentDecision | None) -> None:
        self.state.decision = value

    @property
    def action(self) -> AgentAction | None:
        return self.state.action

    @action.setter
    def action(self, value: AgentAction | None) -> None:
        self.state.action = value

    @property
    def observation(self) -> AgentObservation | None:
        return self.state.observation

    @observation.setter
    def observation(self, value: AgentObservation | None) -> None:
        self.state.observation = value

    @property
    def final_output(self) -> str | None:
        return self.state.final_output

    @final_output.setter
    def final_output(self, value: str | None) -> None:
        self.state.final_output = value

    @property
    def trace(self) -> list[TraceEvent]:
        return self.state.trace

    @trace.setter
    def trace(self, value: list[TraceEvent]) -> None:
        self.state.trace = value


def create_task(brief: dict) -> AgentTask:
    return AgentTask(
        task_id=uuid4().hex,
        context=AgentContext(task_brief=brief),
    )


class Agent:
    def __init__(
        self,
        text_generator: Callable[[str, str], str] = generate_text,
        tool_registry: ToolRegistry | None = None,
        context_builder: ContextBuilder | None = None,
        memory_manager: MemoryManager | None = None,
        planner: Planner | None = None,

    ):
        self.text_generator = text_generator
        self.tool_registry = tool_registry
        self.context_builder = (
            context_builder
            if context_builder is not None
            else ContextBuilder()
        )
        self.memory_manager = memory_manager
        self.planner = planner

    def record_trace(
        self,
        task: AgentTask,
        event_type: str,
        message: str,
    ) -> None:
        task.trace.append(
            create_trace_event(
                event_type=event_type,
                message=message,
            )
        )

    def run_action(
        self,
        task: AgentTask,
        action: AgentAction,
    ) -> AgentTask:
        task.status = TaskStatus.RUNNING
        task.action = action

        self.record_trace(
            task,
            "action_selected",
            action.action_type.value,
        )

        task.observation = self.execute_action(
            task,
            action,
        )


        self.record_trace(
            task,
            "observation_received",
            task.observation.message,
        )

        if task.status == TaskStatus.WAITING_FOR_CONFIRMATION:
            self.record_trace(
                task,
                "task_waiting_for_confirmation",
                "Task requires confirmation before tool execution.",
            )

            return task

        if not task.observation.ok:
            task.status = TaskStatus.FAILED
            task.error = task.observation.data or task.observation.message

            self.record_trace(
                task,
                "task_failed",
                task.error,
            )

            return task

        if action.action_type == ActionType.CALL_TOOL:
            task.final_output = task.observation.data

        if self.check_completion(task):
            task.status = TaskStatus.COMPLETED

            self.record_trace(
                task,
                "task_completed",
                "Task passed the current completion check.",
            )

        else:
            task.status = TaskStatus.FAILED
            task.error = "Task execution produced no final output."

            self.record_trace(
                task,
                "task_failed",
                task.error,
            )

        return task

    def decide(self, task: AgentTask) -> AgentDecision:
        if task.context.task_brief["missing_information"]:
            return AgentDecision(
                decision_type=DecisionType.WAIT_FOR_INPUT,
                reason="The task is missing required information.",
            )

        return AgentDecision(
            decision_type=DecisionType.PROCEED,
            reason="The task has enough information to continue.",
        )

    def select_action(
        self,
        task: AgentTask,
        decision: AgentDecision,
    ) -> AgentAction:
        if decision.decision_type == DecisionType.WAIT_FOR_INPUT:
            return AgentAction(
                action_type=ActionType.REQUEST_INPUT,
                payload={
                    "missing_information":
                        task.context.task_brief[
                            "missing_information"
                        ]
                },
            )

        if self.tool_registry is None:
            return AgentAction(
                action_type=ActionType.GENERATE_RESPONSE,
                payload={},
            )

        selection = select_tool(
            task.task_id,
            task.context.task_brief,
            self.tool_registry.list_tools(),
            self.text_generator,
            context_builder=self.context_builder,
        )

        if selection.action == "call_tool":
            return AgentAction(
                action_type=ActionType.CALL_TOOL,
                payload={
                    "tool_name": selection.tool_name,
                    "arguments": selection.arguments,
                    "confirmed": False,
                },
            )

        return AgentAction(
            action_type=ActionType.GENERATE_RESPONSE,
            payload={},
        )

    def execute_action(
        self,
        task: AgentTask,
        action: AgentAction,
    ) -> AgentObservation:
        if action.action_type == ActionType.REQUEST_INPUT:
            task.status = TaskStatus.WAITING_FOR_INPUT

            return AgentObservation(
                ok=True,
                message=(
                    "Task paused because required "
                    "information is missing."
                ),
            )
        if action.action_type == ActionType.CALL_TOOL:
            if self.tool_registry is None:
                return AgentObservation(
                    ok=False,
                    message="Tool execution failed because no tool registry is configured.",
                )

            tool_name = action.payload["tool_name"]
            arguments = action.payload["arguments"]

            tool = self.tool_registry.get(tool_name)

            if tool is None:
                return AgentObservation(
                    ok=False,
                    message="Tool execution failed.",
                    data=f"Unknown tool: {tool_name}",
                )

            confirmed = action.payload.get(
                "confirmed",
                False,
            )

            if (
                tool.requires_confirmation
                and not confirmed
            ):
                task.status = (
                    TaskStatus.WAITING_FOR_CONFIRMATION
                )

                return AgentObservation(
                    ok=False,
                    message="Tool execution requires confirmation.",
                    data=tool_name,
                )

            result = self.tool_registry.call(
                tool_name,
                arguments,
            )

            if not result.ok:
                return AgentObservation(
                    ok=False,
                    message="Tool execution failed.",
                    data=result.error,
                )

            return AgentObservation(
                ok=True,
                message="Tool execution succeeded.",
                data=str(result.data),
            )

        task.status = TaskStatus.READY

        execution_snapshot = (
            self.context_builder.build_execution_context(
                task.task_id,
                task.context
            )
        )

        execution_prompt = json.dumps(
            execution_snapshot.data,
            ensure_ascii=False,
            indent=2,
        )

        final_output = self.text_generator(
            TASK_EXECUTION_SYSTEM_PROMPT,
            execution_prompt,
        )

        task.final_output = final_output

        return AgentObservation(
            ok=True,
            message="Task execution produced a response.",
            data=final_output,
        )

    def check_completion(self, task: AgentTask) -> bool:
        if task.final_output is None:
            return False

        return bool(task.final_output.strip())

    def run(self, task: AgentTask) -> AgentTask:
        self.record_trace(
            task,
            "task_started",
            "Agent started processing the task.",
        )

        task.status = TaskStatus.RUNNING

        memory_context = self.load_memory_context()
        task.context.memory_context = memory_context

        task.decision = self.decide(task)

        self.record_trace(
            task,
            "decision_made",
            task.decision.decision_type.value,
        )

        try:
            task.action = self.select_action(
                task,
                task.decision,
            )

            self.record_trace(
                task,
                "action_selected",
                task.action.action_type.value,
            )

            task.observation = self.execute_action(
                task,
                task.action,
            )

        except (LLMError, ToolSelectionError) as error:
            task.status = TaskStatus.FAILED
            task.error = str(error)

            task.observation = AgentObservation(
                ok=False,
                message="Task execution failed.",
            )

            self.record_trace(
                task,
                "task_failed",
                task.error,
            )

            return task

        self.record_trace(
            task,
            "observation_received",
            task.observation.message,
        )

        if (
            task.action.action_type == ActionType.CALL_TOOL
            and task.observation.ok
        ):
            task.final_output = task.observation.data

        if task.status == TaskStatus.WAITING_FOR_INPUT:
            self.record_trace(
                task,
                "task_waiting_for_input",
                "Task requires additional information.",
            )

            return task

        if task.status == TaskStatus.WAITING_FOR_CONFIRMATION:
            self.record_trace(
                task,
                "task_waiting_for_confirmation",
                "Task requires confirmation before tool execution.",
            )

            return task

        if self.check_completion(task):
            task.status = TaskStatus.COMPLETED

            self.record_trace(
                task,
                "task_completed",
                "Task passed the current completion check.",
            )

        else:
            task.status = TaskStatus.FAILED
            task.error = "Task execution produced no final output."

            self.record_trace(
                task,
                "task_failed",
                task.error,
            )

        return task
    def load_memory_context(self) -> dict:
        """
        Load useful memories for current execution.
        """

        if self.memory_manager is None:
            return {}


        memory_context = {}


        language_memory = (
            self.memory_manager.retrieve(
                "language"
            )
        )


        if language_memory:
            memory_context["language"] = (
                language_memory.value
            )


        return memory_context

    def save_memory_from_input(
        self,
        user_input: str
    ) -> bool:
        """
        Try to save useful user information into memory.
        """

        if self.memory_manager is None:
            return False


        return self.memory_manager.remember(
            key="user_information",
            value=user_input,
            memory_type="fact",
            source="user",
        )    
    def create_plan(
        self,
        task,
    ):
        """
        Create execution plan for task.
        """

        if self.planner is None:
            return None


        return self.planner.create_plan(
            task
        )    


def create_trace_event(
    event_type: str,
    message: str,
) -> TraceEvent:
    return TraceEvent(
        event_type=event_type,
        message=message,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

def record_trace(
    self,
    task: AgentTask,
    event_type: str,
    message: str,
) -> None:
    task.trace.append(
        create_trace_event(
            event_type=event_type,
            message=message,
        )
    )


