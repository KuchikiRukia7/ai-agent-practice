from agent import Agent, create_task
from memory import MemoryStore
from memory_manager import MemoryManager
from memory_policy import MemoryPolicy


def test_agent_loads_memory_context():
    manager = MemoryManager(
        MemoryStore(),
        MemoryPolicy(),
    )

    manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )

    agent = Agent(memory_manager=manager)

    assert agent.load_memory_context() == {
        "language": "我喜欢Python",
    }


def test_agent_run_passes_memory_to_execution_context():
    manager = MemoryManager(
        MemoryStore(),
        MemoryPolicy(),
    )
    manager.remember(
        key="language",
        value="我喜欢Python",
        memory_type="preference",
        source="user",
    )

    prompts = []

    def fake_text_generator(system_prompt, user_prompt):
        prompts.append(user_prompt)
        return "Generated result"

    task = create_task(
        {
            "summary": "Write code",
            "deliverable": "A Python script",
            "constraints": [],
            "acceptance_criteria": [],
            "missing_information": [],
        }
    )

    result = Agent(
        text_generator=fake_text_generator,
        memory_manager=manager,
    ).run(task)

    assert result.final_output == "Generated result"
    assert result.context.memory_context == {
        "language": "我喜欢Python",
    }
    assert '"memory_context"' in prompts[0]
    assert "我喜欢Python" in prompts[0]
