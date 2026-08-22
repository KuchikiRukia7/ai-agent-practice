from typing import Any, cast

from agent import (
    ActionType,
    AgentAction,
    AgentObservation,
    AgentTask,
    TaskTransitionError,
    TaskStatus,
    create_trace_event,
    get_unresolved_information,
)
from context_builder import ContextBuilder
from execution_contract import (
    ExecutionRequest,
    ExecutionRequestKind,
    ExecutionResult,
)
from runtime_protocols import (
    ActionAgentProtocol,
    ActionExecutorProtocol,
    AgentProtocol,
    ExecutionContextBuilderProtocol,
    LegacyExecutorProtocol,
    MemoryManagerProtocol,
    PlanExecutorProtocol,
    PlannerProtocol,
    TaskAwareMemoryManagerProtocol,
    ToolSelectionContextBuilderProtocol,
)


class AgentRuntime:

    def __init__(
        self,
        agent: AgentProtocol,
        planner: PlannerProtocol | None,
        executor: (
            ActionExecutorProtocol
            | PlanExecutorProtocol
            | LegacyExecutorProtocol
            | None
        ),
        memory_manager: MemoryManagerProtocol | None = None,
        context_builder: ExecutionContextBuilderProtocol | None = None,
    ) -> None:
        self.agent = agent
        self.planner = planner
        self.executor = executor
        self.memory_manager = memory_manager
        self.context_builder = (
            context_builder
            if context_builder is not None
            else ContextBuilder()
        )

    def create_plan(self, task):
        """Create a plan through the injected Planner."""
        if self.planner is None:
            return None

        return self.planner.create_plan(task)

    def execute_plan(self, plan):
        """Execute a plan through the injected Executor."""
        execute_plan = getattr(
            self.executor,
            "execute_plan",
            None,
        )

        if callable(execute_plan):
            return cast(
                PlanExecutorProtocol,
                self.executor,
            ).execute_plan(plan)

        execute = getattr(
            self.executor,
            "execute",
            None,
        )

        if callable(execute):
            return cast(
                LegacyExecutorProtocol,
                self.executor,
            ).execute(plan)

        raise AttributeError(
            "Executor must provide execute_plan() or execute()."
        )

    def execute_request(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResult:
        """Dispatch an action or plan through one Runtime boundary."""
        if request.kind == ExecutionRequestKind.ACTION:
            if request.task is None:
                raise ValueError(
                    "Action execution requests require a task."
                )

            observation = self.execute_action(
                request.task,
                request.payload,
            )
            return ExecutionResult.from_observation(observation)

        if request.kind == ExecutionRequestKind.PLAN:
            result = self.execute_plan(request.payload)
            return ExecutionResult(
                ok=True,
                data=result,
                message="Plan execution completed.",
            )

        raise ValueError(
            f"Unsupported execution request kind: {request.kind}"
        )

    @staticmethod
    def _task_memory_query(task: Any) -> str:
        """Create a stable text query from the current task context."""
        context = getattr(task, "context", None)
        task_brief = getattr(context, "task_brief", task)
        return str(task_brief)

    def load_memory_context(
        self,
        task: Any | None = None,
    ) -> dict[str, Any]:
        """Load task-aware memory before Agent decision-making.

        Older MemoryManager fakes only expose ``retrieve(key)``. They retain
        the previous language-memory fallback until they adopt
        ``retrieve_for_task()``.
        """
        if self.memory_manager is None:
            return {}

        if task is not None:
            retrieve_for_task = getattr(
                self.memory_manager,
                "retrieve_for_task",
                None,
            )
            if callable(retrieve_for_task):
                memory_context = cast(
                    TaskAwareMemoryManagerProtocol,
                    self.memory_manager,
                ).retrieve_for_task(
                    self._task_memory_query(task),
                )
                return dict(memory_context or {})

        language_memory = self.memory_manager.retrieve("language")

        if language_memory is None:
            return {}

        return {"language": language_memory.value}

    def save_memory_from_input(self, user_input: str):
        """Save user information through the Runtime-owned MemoryManager.

        The repository's production MemoryManager accepts structured memory
        fields. The fallback keeps this migration step compatible with the
        smaller ``remember(value)`` fakes used by transitional tests.
        """
        if self.memory_manager is None:
            return None

        remember = getattr(self.memory_manager, "remember", None)
        if not callable(remember):
            raise AttributeError(
                "MemoryManager must provide remember()."
            )

        try:
            return remember(
                key="user_information",
                value=user_input,
                memory_type="fact",
                source="user",
            )
        except TypeError as structured_error:
            try:
                return remember(user_input)
            except TypeError:
                raise structured_error

    def build_context(self, task):
        """
        Build execution context through ContextBuilder.
        """

        if not hasattr(task, "context"):
            return None

        return cast(
            ExecutionContextBuilderProtocol,
            self.context_builder,
        ).build_execution_context(
            task.task_id,
            task.context,
        )

    def build_tool_selection_context(self, task: AgentTask) -> Any | None:
        """Build tool-selection context before Agent chooses an action."""
        if not hasattr(task, "context"):
            return None

        list_tools = getattr(self.executor, "list_tools", None)
        if not callable(list_tools):
            return None

        has_available_tools = getattr(
            self.executor,
            "has_available_tools",
            None,
        )
        if callable(has_available_tools) and not has_available_tools():
            return None

        if not callable(has_available_tools):
            return None

        tools = list_tools()

        return cast(
            ToolSelectionContextBuilderProtocol,
            self.context_builder,
        ).build_tool_selection_context(
            task.task_id,
            task.context.task_brief,
            tools,
        )

    def record_trace(
        self,
        task,
        event_type: str,
        message: str,
    ) -> None:
        """Record a Runtime lifecycle event for a stateful task."""
        if not hasattr(task, "trace"):
            return

        task.trace.append(
            create_trace_event(
                event_type=event_type,
                message=message,
            )
        )

    def start_task(self, task) -> None:
        """Move a task into the running state."""
        if not hasattr(task, "status"):
            return

        if task.status not in {
            TaskStatus.CREATED,
            TaskStatus.READY,
        }:
            raise TaskTransitionError(
                "Task cannot be started from status: "
                f"{task.status.value}"
            )

        task.status = TaskStatus.RUNNING
        self.record_trace(
            task,
            "runtime_started",
            "AgentRuntime started the task.",
        )

    def complete_task(self, task, result) -> None:
        """Store the execution result and mark the task complete."""
        if not hasattr(task, "status"):
            return

        task.final_output = result
        task.status = TaskStatus.COMPLETED
        self.record_trace(
            task,
            "runtime_completed",
            "AgentRuntime completed the task.",
        )

    def fail_task(self, task, error: str) -> None:
        """Store an execution error and mark the task failed."""
        if not hasattr(task, "status"):
            return

        task.error = error
        task.status = TaskStatus.FAILED
        self.record_trace(
            task,
            "runtime_failed",
            error,
        )

    @staticmethod
    def _require_status(
        task: AgentTask,
        expected_status: TaskStatus,
    ) -> None:
        if task.status != expected_status:
            raise TaskTransitionError(
                "Task must be in status "
                f"{expected_status.value}, but is "
                f"{task.status.value}."
            )

    def resume_with_input(
        self,
        task: AgentTask,
        provided_information: dict[str, Any],
    ) -> AgentTask:
        """Resume a task after receiving structured missing information."""
        self._require_status(
            task,
            TaskStatus.WAITING_FOR_INPUT,
        )

        if not isinstance(provided_information, dict):
            raise TypeError(
                "provided_information must be a dictionary."
            )

        if not provided_information:
            raise ValueError(
                "At least one input value is required."
            )

        missing_information = set(
            task.context.task_brief.get(
                "missing_information",
                [],
            )
        )
        existing_information = task.context.get_runtime_value(
            "resolved_information",
            {},
        )
        if not isinstance(existing_information, dict):
            existing_information = {}

        known_information = (
            missing_information
            | set(existing_information)
        )
        unexpected_information = (
            set(provided_information)
            - known_information
        )
        if unexpected_information:
            raise ValueError(
                "Unexpected input fields: "
                f"{sorted(unexpected_information)}"
            )

        resolved_information = {
            **existing_information,
            **provided_information,
        }
        task.context.set_runtime_value(
            "resolved_information",
            resolved_information,
            source="user",
        )
        self.record_trace(
            task,
            "input_received",
            "Task received additional information.",
        )

        unresolved_information = get_unresolved_information(task)
        if unresolved_information:
            if (
                task.action is not None
                and task.action.action_type == ActionType.REQUEST_INPUT
            ):
                task.action = AgentAction(
                    action_type=ActionType.REQUEST_INPUT,
                    payload={
                        "missing_information": unresolved_information,
                    },
                )

            task.observation = AgentObservation(
                ok=True,
                message=(
                    "Task still requires additional information."
                ),
            )
            self.record_trace(
                task,
                "task_waiting_for_input",
                "Task requires additional information.",
            )
            return task

        task.status = TaskStatus.READY
        self.record_trace(
            task,
            "task_ready",
            "Task received all required information.",
        )
        return self.run(task)

    def resume_with_confirmation(
        self,
        task: AgentTask,
        confirmed: bool,
    ) -> AgentTask:
        """Resume or reject a task waiting for tool confirmation."""
        self._require_status(
            task,
            TaskStatus.WAITING_FOR_CONFIRMATION,
        )

        if not isinstance(confirmed, bool):
            raise TypeError("confirmed must be a boolean.")

        action = task.action
        if action is None or action.action_type != ActionType.CALL_TOOL:
            raise TaskTransitionError(
                "A waiting-confirmation task must have a tool action."
            )

        self.record_trace(
            task,
            "confirmation_received",
            "Task received tool confirmation decision.",
        )

        if not confirmed:
            tool_name = action.payload.get("tool_name")
            task.observation = AgentObservation(
                ok=False,
                message="Tool execution was not confirmed.",
                data=tool_name,
            )
            self.record_trace(
                task,
                "observation_received",
                task.observation.message,
            )
            self.fail_task(
                task,
                "Tool execution was not confirmed.",
            )
            return task

        confirmed_payload = {
            **action.payload,
            "confirmed": True,
        }
        confirmed_action = AgentAction(
            action_type=action.action_type,
            payload=confirmed_payload,
        )
        return self.run_action(task, confirmed_action)

    @staticmethod
    def _observation_from_result(
        result: ExecutionResult,
    ) -> AgentObservation:
        """Convert a normalized result to the existing Agent observation."""
        return AgentObservation(
            ok=result.ok,
            message=result.message,
            data=result.data,
            waiting_for_confirmation=result.waiting_for_confirmation,
        )

    def execute_action(
        self,
        task: AgentTask,
        action: AgentAction,
    ) -> AgentObservation:
        """Execute a selected action through the Runtime-owned Executor."""
        if action.action_type == ActionType.REQUEST_INPUT:
            task.status = TaskStatus.WAITING_FOR_INPUT
            return AgentObservation(
                ok=True,
                message=(
                    "Task paused because required information is missing."
                ),
            )

        if action.action_type == ActionType.CALL_TOOL:
            execute_action = getattr(
                self.executor,
                "execute_action",
                None,
            )
            if not callable(execute_action):
                raise AttributeError(
                    "Executor must provide execute_action()."
                )

            observation = cast(
                ActionExecutorProtocol,
                self.executor,
            ).execute_action(action)

            if observation.waiting_for_confirmation:
                task.status = TaskStatus.WAITING_FOR_CONFIRMATION

            return observation

        generate_response = getattr(
            self.agent,
            "generate_response",
            None,
        )
        if not callable(generate_response):
            raise AttributeError(
                "Agent must provide generate_response() for response actions."
            )

        task.status = TaskStatus.READY
        final_output = cast(
            ActionAgentProtocol,
            self.agent,
        ).generate_response(
            task,
            execution_context=getattr(
                task.context,
                "execution_context",
                None,
            ),
        )
        return AgentObservation(
            ok=True,
            message="Task execution produced a response.",
            data=final_output,
        )

    def _finish_action(
        self,
        task: AgentTask,
        action: AgentAction,
        observation: AgentObservation,
    ) -> AgentTask:
        """Apply an Executor observation to task state."""
        task.observation = observation
        self.record_trace(
            task,
            "observation_received",
            observation.message,
        )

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

        if not observation.ok:
            self.fail_task(
                task,
                observation.data or observation.message,
            )
            return task

        task.final_output = observation.data
        if task.final_output is None or not str(task.final_output).strip():
            self.fail_task(
                task,
                "Task execution produced no final output.",
            )
            return task

        self.complete_task(task, task.final_output)
        return task

    def run_action(
        self,
        task: AgentTask,
        action: AgentAction,
    ) -> AgentTask:
        """Run one selected action under Runtime lifecycle control."""
        if task.status not in {
            TaskStatus.CREATED,
            TaskStatus.READY,
            TaskStatus.RUNNING,
            TaskStatus.WAITING_FOR_CONFIRMATION,
        }:
            raise TaskTransitionError(
                "Action cannot be started from status: "
                f"{task.status.value}"
            )

        task.status = TaskStatus.RUNNING
        task.action = action
        self.record_trace(
            task,
            "action_selected",
            action.action_type.value,
        )

        try:
            result = self.execute_request(
                ExecutionRequest.for_action(task, action),
            )
            observation = self._observation_from_result(result)
        except Exception as error:
            task.observation = AgentObservation(
                ok=False,
                message="Task execution failed.",
            )
            self.fail_task(task, str(error))
            return task

        return self._finish_action(task, action, observation)

    def _run_agent_action(
        self,
        task: AgentTask,
        decision: Any,
    ) -> AgentTask:
        """Run Agent reasoning while keeping state and execution in Runtime."""
        selection_context = self.build_tool_selection_context(task)
        list_tools = getattr(self.executor, "list_tools", None)
        available_tools = list_tools() if callable(list_tools) else []

        action = cast(
            ActionAgentProtocol,
            self.agent,
        ).select_action(
            task,
            decision,
            available_tools=available_tools,
            selection_context=selection_context,
        )
        return self.run_action(task, action)

    def run(self, task):
        """Run a task and manage its lifecycle when state is available."""
        stateful_task = hasattr(task, "status")
        self.start_task(task)

        try:
            memory_context = self.load_memory_context(task)

            if hasattr(task, "context"):
                task.context.memory_context = memory_context

                execution_context = self.build_context(task)

                if execution_context is not None:
                    task.context.execution_context = execution_context

            decision = self.agent.decide(task)

            if hasattr(task, "decision"):
                task.decision = decision

            select_action = getattr(
                self.agent,
                "select_action",
                None,
            )

            if callable(select_action):
                self.record_trace(
                    task,
                    "decision_made",
                    getattr(
                        getattr(decision, "decision_type", None),
                        "value",
                        str(decision),
                    ),
                )

                if not decision:
                    message = "Agent decision did not approve execution."
                    self.fail_task(task, message)
                    return task if stateful_task else None

                return self._run_agent_action(task, decision)

            if not decision:
                message = "Agent decision did not approve execution."
                self.fail_task(task, message)
                return task if stateful_task else None

            plan = self.create_plan(task)

            if plan is None:
                message = "Planner did not create a plan."
                self.fail_task(task, message)
                return task if stateful_task else None

            self.record_trace(
                task,
                "plan_created",
                "AgentRuntime created a plan.",
            )

            execution_result = self.execute_request(
                ExecutionRequest.for_plan(plan),
            )

            self.record_trace(
                task,
                "execution_finished",
                "AgentRuntime finished plan execution.",
            )

            self.complete_task(task, execution_result.data)
            return (
                task
                if stateful_task
                else execution_result.data
            )

        except Exception as error:
            if stateful_task and not getattr(task, "observation", None):
                task.observation = AgentObservation(
                    ok=False,
                    message="Task execution failed.",
                )

            self.fail_task(task, str(error))

            if stateful_task:
                return task

            raise
