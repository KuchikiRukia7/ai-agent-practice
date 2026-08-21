from agent import Agent


def test_agent_supports_slim_constructor_with_default_dependencies():
    generator = lambda system_prompt, user_prompt: "result"

    agent = Agent(text_generator=generator)

    assert agent.text_generator is generator
    assert not hasattr(agent, "memory_manager")
    assert not hasattr(agent, "context_builder")
    assert not hasattr(agent, "tool_registry")
    assert not hasattr(agent, "planner")
    assert not hasattr(agent, "run")


def test_agent_rejects_runtime_owned_dependencies():
    for name in ("tool_registry", "context_builder", "planner", "memory_manager"):
        try:
            Agent(**{name: object()})
        except TypeError:
            continue

        raise AssertionError(f"Agent accepted runtime dependency: {name}")
