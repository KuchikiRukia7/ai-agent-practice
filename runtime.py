from agent import TaskStatus, create_trace_event


class AgentRuntime:

    def __init__(
        self,
        agent,
        planner,
        executor,
        memory_manager=None,
        context_builder=None,
    ):
        self.agent = agent
        self.planner = planner
        self.executor = executor
        self.memory_manager = memory_manager
        self.context_builder = context_builder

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
            return execute_plan(plan)

        execute = getattr(
            self.executor,
            "execute",
            None,
        )

        if callable(execute):
            return execute(plan)

        raise AttributeError(
            "Executor must provide execute_plan() or execute()."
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

    def run(self, task):
        """Run a task and manage its lifecycle when state is available."""
        stateful_task = hasattr(task, "status")
        self.start_task(task)

        try:
            decision = self.agent.decide(task)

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

            result = self.execute_plan(plan)

            self.record_trace(
                task,
                "execution_finished",
                "AgentRuntime finished plan execution.",
            )

            self.complete_task(task, result)
            return task if stateful_task else result

        except Exception as error:
            self.fail_task(task, str(error))

            if stateful_task:
                return task

            raise
