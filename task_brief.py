import json
from dataclasses import dataclass


@dataclass(frozen=True)
class TaskBrief:
    """Minimal structured task input used by the planner."""

    description: str


REQUIRED_FIELDS = {
    "summary",
    "deliverable",
    "constraints",
    "acceptance_criteria",
    "missing_information",
}


class TaskBriefError(Exception):
    pass

def parse_task_brief(raw_text: str) -> dict:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise TaskBriefError(
            "Model output is not valid JSON."
        ) from error

    if not isinstance(data, dict):
        raise TaskBriefError(
            "Task brief must be a JSON object."
        )

    actual_fields = set(data.keys())

    missing_fields = REQUIRED_FIELDS - actual_fields

    if missing_fields:
        raise TaskBriefError(
            f"Task brief is missing required fields: "
            f"{sorted(missing_fields)}"
        )

    extra_fields = actual_fields - REQUIRED_FIELDS

    if extra_fields:
        raise TaskBriefError(
            f"Task brief contains unexpected fields: "
            f"{sorted(extra_fields)}"
        )

    if not isinstance(data["summary"], str):
        raise TaskBriefError(
            "summary must be a string."
        )

    if not isinstance(data["deliverable"], str):
        raise TaskBriefError(
            "deliverable must be a string."
        )

    if not isinstance(data["constraints"], list):
        raise TaskBriefError(
            "constraints must be a list."
        )

    if not isinstance(data["acceptance_criteria"], list):
        raise TaskBriefError(
            "acceptance_criteria must be a list."
        )

    if not isinstance(data["missing_information"], list):
        raise TaskBriefError(
            "missing_information must be a list."
        )

    return data
