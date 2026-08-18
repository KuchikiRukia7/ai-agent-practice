import pytest

from task_brief import TaskBriefError, parse_task_brief


def test_parse_valid_task_brief():
    raw_text = """
    {
      "summary": "测试任务",
      "deliverable": "一个测试结果",
      "constraints": [],
      "acceptance_criteria": ["结果可以验证"],
      "missing_information": []
    }
    """

    result = parse_task_brief(raw_text)

    assert result["summary"] == "测试任务"
    assert result["deliverable"] == "一个测试结果"
    assert result["constraints"] == []
    assert result["acceptance_criteria"] == ["结果可以验证"]
    assert result["missing_information"] == []


def test_reject_invalid_json():
    with pytest.raises(
        TaskBriefError,
        match="Model output is not valid JSON",
    ):
        parse_task_brief("this is not json")


def test_reject_missing_fields():
    raw_text = """
    {
      "summary": "测试任务"
    }
    """

    with pytest.raises(
        TaskBriefError,
        match="missing required fields",
    ):
        parse_task_brief(raw_text)


def test_reject_extra_fields():
    raw_text = """
    {
      "summary": "测试任务",
      "deliverable": "一个测试结果",
      "constraints": [],
      "acceptance_criteria": [],
      "missing_information": [],
      "priority": "high"
    }
    """

    with pytest.raises(
        TaskBriefError,
        match="unexpected fields",
    ):
        parse_task_brief(raw_text)


def test_reject_wrong_constraints_type():
    raw_text = """
    {
      "summary": "测试任务",
      "deliverable": "一个测试结果",
      "constraints": "没有约束",
      "acceptance_criteria": [],
      "missing_information": []
    }
    """

    with pytest.raises(
        TaskBriefError,
        match="constraints must be a list",
    ):
        parse_task_brief(raw_text)