import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable
from uuid import uuid4
from datetime import datetime, timezone

from llm import LLMError, generate_text
from prompts import TASK_EXECUTION_SYSTEM_PROMPT


class TaskStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    WAITING_FOR_INPUT = "waiting_for_input"
    READY = "ready"
    COMPLETED = "completed"
    FAILED = "failed"


class DecisionType(str, Enum):
    WAIT_FOR_INPUT = "wait_for_input"
    PROCEED = "proceed"


class ActionType(str, Enum):
    REQUEST_INPUT = "request_input"
    GENERATE_RESPONSE = "generate_response"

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
class AgentTask:
    task_id: str
    brief: dict
    status: TaskStatus = TaskStatus.CREATED
    error: str | None = None
    decision: AgentDecision | None = None
    action: AgentAction | None = None
    observation: AgentObservation | None = None
    final_output: str | None = None
    trace: list[TraceEvent] = field(default_factory=list)


def create_task(brief: dict) -> AgentTask:
    return AgentTask(
        task_id=uuid4().hex,
        brief=brief,
    )


class Agent:
    def __init__(
        self,
        text_generator: Callable[[str, str], str] = generate_text,
    ):
        self.text_generator = text_generator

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

    def decide(self, task: AgentTask) -> AgentDecision:
        if task.brief["missing_information"]:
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
                    "missing_information": task.brief[
                        "missing_information"
                    ]
                },
            )

        return AgentAction(
            action_type=ActionType.GENERATE_RESPONSE,
            payload={
                "brief": task.brief,
            },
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

        task.status = TaskStatus.READY

        execution_prompt = json.dumps(
            task.brief,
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

        task.decision = self.decide(task)

        self.record_trace(
            task,
            "decision_made",
            task.decision.decision_type.value,
        )

        task.action = self.select_action(
            task,
            task.decision,
        )

        self.record_trace(
            task,
            "action_selected",
            task.action.action_type.value,
        )

        try:
            task.observation = self.execute_action(
                task,
                task.action,
            )

        except LLMError as error:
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

        if task.status == TaskStatus.WAITING_FOR_INPUT:
            self.record_trace(
                task,
                "task_waiting_for_input",
                "Task requires additional information.",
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