from agent_context import AgentContext, ContextValue
from context_builder import ContextBuilder
from context_policy import ContextPolicy


def make_brief():
    return {
        "summary": "Use the current context.",
        "deliverable": "A result.",
        "constraints": [],
        "acceptance_criteria": [],
        "missing_information": [],
    }


def test_context_policy_can_exclude_runtime_and_memory_context():
    context = AgentContext(
        task_brief=make_brief(),
        runtime_data={
            "request_language": ContextValue(
                value="Chinese",
                source="request",
            ),
        },
        memory_context={"language": "Python"},
    )

    snapshot = ContextBuilder().build_execution_context(
        "task-policy",
        context,
        policy=ContextPolicy(
            include_runtime_context=False,
            include_memory_context=False,
        ),
    )

    assert snapshot.data == {
        "task_brief": make_brief(),
    }


def test_context_policy_includes_enabled_context_sections():
    context = AgentContext(
        task_brief=make_brief(),
        runtime_data={
            "request_language": ContextValue(
                value="Chinese",
                source="request",
            ),
        },
        memory_context={"language": "Python"},
    )

    snapshot = ContextBuilder().build_execution_context(
        "task-policy",
        context,
        policy=ContextPolicy(
            include_runtime_context=True,
            include_memory_context=True,
        ),
    )

    assert snapshot.data["memory_context"] == {
        "language": "Python",
    }
    assert snapshot.data["runtime_context"] == {
        "request_language": "Chinese",
    }


def test_tool_selection_and_execution_snapshots_share_task_versions():
    builder = ContextBuilder()
    brief = make_brief()

    tool_snapshot = builder.build_tool_selection_context(
        "task-versioned",
        brief,
        [],
    )
    execution_snapshot = builder.build_execution_context(
        "task-versioned",
        AgentContext(task_brief=brief),
    )

    assert tool_snapshot.version == 1
    assert execution_snapshot.version == 2
