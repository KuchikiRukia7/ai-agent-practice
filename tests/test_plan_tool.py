from plan import Plan


def test_plan_step_supports_tool():

    plan = Plan(
        goal="Calculate"
    )


    step = plan.add_step(
        description="Calculate numbers",
        tool_name="add_numbers",
        arguments={
            "a": 12,
            "b": 8,
        },
    )


    assert step.tool_name == (
        "add_numbers"
    )


    assert step.arguments["a"] == 12