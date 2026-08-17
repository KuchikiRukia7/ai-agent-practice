import os

from dotenv import load_dotenv
from openai import OpenAI, BadRequestError


load_dotenv()

api_key = os.environ.get("DEEPSEEK_API_KEY")

if not api_key:
    raise RuntimeError("DEEPSEEK_API_KEY is not set.")


client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com",
)


system_prompt = "You are a concise and helpful assistant."

user_prompt = (
    "请用两到三句话向一个刚开始学习 AI Agent 的学生解释："
    "AI Agent 与普通聊天机器人的核心区别是什么？"
)


try:
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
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

    print("=== Response ===")
    print("Model:", response.model)
    print("Content:", response.choices[0].message.content)

except BadRequestError as error:
    print("=== API Request Error ===")
    print("Error type:", type(error).__name__)
    print("Error message:", error)