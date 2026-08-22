from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4
from datetime import datetime, timezone
from agent_context import AgentContext
from llm import generate_text
from prompts import TASK_EXECUTION_SYSTEM_PROMPT
from runtime_protocols import TextGeneratorProtocol


from tool_selection import select_tool


class TaskStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    WAITING_FOR_INPUT = "waiting_for_input"
    WAITING_FOR_CONFIRMATION = "waiting_for_confirmation"
    READY = "ready"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskTransitionError(ValueError):
    """Raised when a task attempts an invalid lifecycle transition."""


TASK_STATUS_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.CREATED: frozenset({
        TaskStatus.RUNNING,
        TaskStatus.FAILED,
    }),
    TaskStatus.RUNNING: frozenset({
        TaskStatus.READY,
        TaskStatus.WAITING_FOR_INPUT,
        TaskStatus.WAITING_FOR_CONFIRMATION,
        TaskStatus.COMPLETED,
        TaskStatus.FAILED,
    }),
    TaskStatus.READY: frozenset({
        TaskStatus.RUNNING,
        TaskStatus.COMPLETED,
        TaskStatus.FAILED,
    }),
    TaskStatus.WAITING_FOR_INPUT: frozenset({
        TaskStatus.READY,
        TaskStatus.FAILED,
    }),
    TaskStatus.WAITING_FOR_CONFIRMATION: frozenset({
        TaskStatus.RUNNING,
        TaskStatus.FAILED,
    }),
    TaskStatus.COMPLETED: frozenset(),
    TaskStatus.FAILED: frozenset(),
}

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
    payload: dict[str, Any]


@dataclass
class AgentObservation:
    ok: bool
    message: str
    data: str | None = None
    waiting_for_confirmation: bool = False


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
        current_status = self.state.status

        if current_status == value:
            return

        allowed_statuses = TASK_STATUS_TRANSITIONS[current_status]
        if value not in allowed_statuses:
            raise TaskTransitionError(
                "Invalid task status transition: "
                f"{current_status.value} -> {value.value}"
            )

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


def create_task(brief: dict[str, Any]) -> AgentTask:
    return AgentTask(
        task_id=uuid4().hex,
        context=AgentContext(task_brief=brief),
    )


def get_unresolved_information(task: AgentTask) -> list[Any]:
    """Return missing fields that have not been supplied during resume."""
    missing_information = task.context.task_brief.get(
        "missing_information",
        [],
    )
    resolved_information = task.context.get_runtime_value(
        "resolved_information",
        {},
    )

    if not isinstance(resolved_information, dict):
        resolved_information = {}

    return [
        item
        for item in missing_information
        if item not in resolved_information
    ]


class Agent:
    """Reasoning component that decides and selects actions."""

    def __init__(
        self,
        text_generator: TextGeneratorProtocol = generate_text,
    ):
        self.text_generator = text_generator

    def decide(self, task: AgentTask) -> AgentDecision:
        if get_unresolved_information(task):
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
        *,
        available_tools: list[Any] | None = None,
        selection_context: Any = None,
    ) -> AgentAction:
        if decision.decision_type == DecisionType.WAIT_FOR_INPUT:
            return AgentAction(
                action_type=ActionType.REQUEST_INPUT,
                payload={
                    "missing_information":
                        get_unresolved_information(task)
                },
            )

        if available_tools is None:
            available_tools = []

        if not available_tools and selection_context is None:
            return AgentAction(
                action_type=ActionType.GENERATE_RESPONSE,
                payload={},
            )

        selection = select_tool(
            task.task_id,
            task.context.task_brief,
            available_tools,
            self.text_generator,
            selection_snapshot=selection_context,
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

    def generate_response(
        self,
        task: AgentTask,
        execution_context: Any = None,
    ) -> str:
        """Generate a response from a Runtime-prepared context snapshot."""
        if execution_context is None:
            execution_context = getattr(
                task.context,
                "execution_context",
                None,
            )

        if execution_context is None:
            data = {"task_brief": task.context.task_brief}
        else:
            data = getattr(execution_context, "data", execution_context)

        execution_prompt = json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        )

        return self.text_generator(
            TASK_EXECUTION_SYSTEM_PROMPT,
            execution_prompt,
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

