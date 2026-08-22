from dotenv import load_dotenv

from llm import LLMError, generate_text
from prompts import TASK_BRIEF_SYSTEM_PROMPT
from task_brief import TaskBriefError, parse_task_brief
from agent import TaskStatus, create_task
from application import create_application_runtime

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
        print("Acceptance Criteria:", task_brief["acceptance_criteria"])
        print("Missing Information:", task_brief["missing_information"])

        task = create_task(task_brief)

        print("[INFO] Agent task created.")
        print("Task ID:", task.task_id)
        print("Initial status:", task.status.value)

        runtime = create_application_runtime()

        task = runtime.run(task)
        print("[INFO] AgentRuntime run finished.")
        print("Decision:", task.decision.decision_type.value)
        print("Decision reason:", task.decision.reason)
        print("Action:", task.action.action_type.value)
        print("Observation:", task.observation.message)
        print("Current status:", task.status.value)

        if task.status == TaskStatus.WAITING_FOR_INPUT:
            print("\n=== Missing Information ===")

            for item in task.context.task_brief[
                "missing_information"
            ]:
                print("-", item)

        elif task.status == TaskStatus.WAITING_FOR_CONFIRMATION:
            print("\n=== Confirmation Required ===")
            print("The selected tool requires confirmation before execution.")

            if task.action is not None:
                print(
                    "Tool:",
                    task.action.payload.get("tool_name"),
                )

        elif task.status == TaskStatus.COMPLETED:
            print("\n=== Final Output ===")
            print(task.final_output)

        elif task.status == TaskStatus.FAILED:
            print("\n=== Task Failed ===")
            print(task.error)

        print("\n=== Trace ===")

        for event in task.trace:
            print(
                f"{event.timestamp} "
                f"[{event.event_type}] "
                f"{event.message}"
            )

    except LLMError as error:
        print("=== LLM Error ===")
        print("Error:", error)

    except TaskBriefError as error:
        print("=== Invalid Model Output ===")
        print("Error:", error)


if __name__ == "__main__":
    main()
