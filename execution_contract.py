"""Common request and result types for Runtime execution dispatch."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ExecutionRequestKind(str, Enum):
    """The two execution sources supported by the current Runtime."""

    ACTION = "action"
    PLAN = "plan"


@dataclass(frozen=True)
class ExecutionRequest:
    """A normalized request sent through the Runtime execution boundary."""

    kind: ExecutionRequestKind
    payload: Any
    task: Any | None = None

    @classmethod
    def for_action(cls, task: Any, action: Any) -> "ExecutionRequest":
        return cls(
            kind=ExecutionRequestKind.ACTION,
            payload=action,
            task=task,
        )

    @classmethod
    def for_plan(cls, plan: Any) -> "ExecutionRequest":
        return cls(
            kind=ExecutionRequestKind.PLAN,
            payload=plan,
        )


@dataclass(frozen=True)
class ExecutionResult:
    """Normalized result returned by the Runtime execution boundary."""

    ok: bool
    data: Any = None
    message: str = ""
    error: str | None = None
    waiting_for_confirmation: bool = False

    @classmethod
    def from_observation(cls, observation: Any) -> "ExecutionResult":
        ok = bool(observation.ok)
        data = observation.data
        message = observation.message

        return cls(
            ok=ok,
            data=data,
            message=message,
            error=None if ok else data or message,
            waiting_for_confirmation=(
                observation.waiting_for_confirmation
            ),
        )
