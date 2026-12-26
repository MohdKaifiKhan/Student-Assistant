from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools import ai_client


def test_groq_settings_use_existing_environment_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ai_client, "load_dotenv", lambda: None)
    monkeypatch.setenv("AI_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.delenv("GROQ_MODEL", raising=False)

    settings = ai_client.load_ai_settings()

    assert settings.provider == "groq"
    assert settings.api_key == "test-key"
    assert settings.model == "openai/gpt-oss-120b"


def test_missing_provider_key_is_reported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ai_client, "load_dotenv", lambda: None)
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="OPENAI_API_KEY is missing"):
        ai_client.load_ai_settings()


def test_openai_settings_use_openai_key_and_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ai_client, "load_dotenv", lambda: None)
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-openai-model")

    settings = ai_client.load_ai_settings()

    assert settings.provider == "openai"
    assert settings.api_key == "test-openai-key"
    assert settings.model == "test-openai-model"


def test_generate_response_uses_provider_and_returns_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ai_client, "load_dotenv", lambda: None)
    for name in (
        "AI_PROVIDER",
        "GROQ_API_KEY",
        "GROQ_MODEL",
        "OPENAI_API_KEY",
        "OPENAI_MODEL",
    ):
        monkeypatch.delenv(name, raising=False)
    client = Mock()
    client.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="  Answer from the model.  ")
            )
        ]
    )
    openai_factory = Mock(return_value=client)
    monkeypatch.setattr(ai_client, "OpenAI", openai_factory)

    answer = ai_client.generate_response(
        [{"role": "user", "content": "What is gravity?"}],
        secrets={
            "AI_PROVIDER": "groq",
            "GROQ_API_KEY": "test-key",
            "GROQ_MODEL": "test-model",
        },
    )

    assert answer == "Answer from the model."
    assert openai_factory.call_args.kwargs == {
        "api_key": "test-key",
        "base_url": ai_client.GROQ_BASE_URL,
    }
    assert client.chat.completions.create.call_args.kwargs["model"] == "test-model"


def test_streamlit_secrets_must_contain_string_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ai_client, "load_dotenv", lambda: None)
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(TypeError, match="GROQ_API_KEY must be a string"):
        ai_client.load_ai_settings({"AI_PROVIDER": "groq", "GROQ_API_KEY": 123})


def test_openai_client_uses_default_base_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        ai_client,
        "load_ai_settings",
        lambda: ai_client.AISettings(
            provider="openai",
            api_key="test-key",
            model="test-model",
        ),
    )
    client = Mock()
    client.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="Answer."))]
    )
    openai_factory = Mock(return_value=client)
    monkeypatch.setattr(ai_client, "OpenAI", openai_factory)

    answer = ai_client.generate_response(
        [{"role": "user", "content": "What is gravity?"}]
    )

    assert answer == "Answer."
    assert openai_factory.call_args.kwargs == {"api_key": "test-key"}


def test_generate_response_rejects_empty_completion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        ai_client,
        "load_ai_settings",
        lambda: ai_client.AISettings(
            provider="openai",
            api_key="test-key",
            model="test-model",
        ),
    )
    client = Mock()
    client.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="  "))]
    )
    monkeypatch.setattr(ai_client, "OpenAI", Mock(return_value=client))

    with pytest.raises(RuntimeError, match="empty answer"):
        ai_client.generate_response([{"role": "user", "content": "What is gravity?"}])
