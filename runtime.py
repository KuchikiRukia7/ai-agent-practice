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

    def run(self, task):
        """Coordinate decision, planning, and execution."""
        decision = self.agent.decide(task)

        if not decision:
            return None

        plan = self.create_plan(task)

        if plan is None:
            return None

        return self.execute_plan(plan)
