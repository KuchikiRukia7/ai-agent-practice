import pytest

from llm import LLMError, generate_text


def test_generate_text_rejects_missing_api_key(monkeypatch):
    monkeypatch.delenv(
        "DEEPSEEK_API_KEY",
        raising=False,
    )

    with pytest.raises(
        LLMError,
        match="DEEPSEEK_API_KEY is not set",
    ):
        generate_text(
            system_prompt="test",
            user_prompt="test",
        )