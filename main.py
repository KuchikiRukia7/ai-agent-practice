from dotenv import load_dotenv

from llm import LLMError, generate_text
from prompts import TASK_BRIEF_SYSTEM_PROMPT
from task_brief import TaskBriefError, parse_task_brief


def main():
    load_dotenv()

    user_prompt = input("请输入一个任务需求：").strip()

    if not user_prompt:
        raise ValueError("Task request cannot be empty.")

    try:
        print("[INFO] Sending request to LLM...")

        raw_content = generate_text(
            system_prompt=TASK_BRIEF_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        print("[INFO] LLM response received.")

        task_brief = parse_task_brief(raw_content)

        print("[INFO] Task brief validated.")

        print("=== Task Brief ===")
        print("Summary:", task_brief["summary"])
        print("Deliverable:", task_brief["deliverable"])
        print("Constraints:", task_brief["constraints"])
        print(
            "Acceptance Criteria:",
            task_brief["acceptance_criteria"],
        )
        print(
            "Missing Information:",
            task_brief["missing_information"],
        )

    except LLMError as error:
        print("=== LLM Error ===")
        print("Error:", error)

    except TaskBriefError as error:
        print("=== Invalid Model Output ===")
        print("Error:", error)


if __name__ == "__main__":
    main()