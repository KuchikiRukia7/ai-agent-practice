import os

from openai import BadRequestError, OpenAI

from config import DEEPSEEK_BASE_URL, MODEL_NAME


class LLMError(Exception):
    pass


def generate_text(system_prompt: str, user_prompt: str) -> str:
    api_key = os.environ.get("DEEPSEEK_API_KEY")

    if not api_key:
        raise LLMError("DEEPSEEK_API_KEY is not set.")

    client = OpenAI(
        api_key=api_key,
        base_url=DEEPSEEK_BASE_URL,
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            stream=False,
            extra_body={
                "thinking": {
                    "type": "disabled"
                }
            },
        )

    except BadRequestError as error:
        raise LLMError(
            "LLM request was rejected by the provider."
        ) from error

    return response.choices[0].message.content