"""OpenAI-compatible client for Groq or OpenAI chat completions."""

import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

AIProvider = Literal["groq", "openai"]
GROQ_BASE_URL = "https://api.groq.com/openai/v1"


@dataclass(frozen=True)
class AISettings:
    """Provider configuration loaded from environment variables."""

    provider: AIProvider
    api_key: str
    model: str


def load_ai_settings(
    secrets: Mapping[str, object] | None = None,
) -> AISettings:
    """Load provider credentials without exposing them in logs or responses."""
    load_dotenv()

    def get_setting(name: str, default: str = "") -> str:
        value: object | None = os.getenv(name)
        if value is None and secrets is not None:
            value = secrets.get(name)
        if value is None:
            value = default
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string.")
        return value.strip()

    provider_name = get_setting("AI_PROVIDER", "groq").lower()
    if provider_name not in ("groq", "openai"):
        raise ValueError("AI_PROVIDER must be either 'groq' or 'openai'.")

    provider: AIProvider = provider_name
    key_name = "GROQ_API_KEY" if provider == "groq" else "OPENAI_API_KEY"
    api_key = get_setting(key_name)
    if not api_key:
        raise RuntimeError(
            f"{key_name} is missing. Configure it in deployment secrets or "
            "the project-root .env file."
        )

    default_model = "openai/gpt-oss-120b" if provider == "groq" else "gpt-4o-mini"
    model_key = "GROQ_MODEL" if provider == "groq" else "OPENAI_MODEL"
    model = get_setting(model_key, default_model)
    if not model:
        raise ValueError(f"{model_key} must not be empty.")

    return AISettings(provider=provider, api_key=api_key, model=model)


def _normalize_messages(
    messages: Sequence[Mapping[str, str]],
) -> list[ChatCompletionMessageParam]:
    """Validate app messages and build the provider SDK's expected payload."""
    if not messages:
        raise ValueError("At least one chat message is required.")

    normalized: list[ChatCompletionMessageParam] = []
    for index, message in enumerate(messages):
        role = message.get("role")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"Chat message {index} must have non-empty text.")
        if role == "system":
            normalized.append({"role": "system", "content": content})
        elif role == "user":
            normalized.append({"role": "user", "content": content})
        elif role == "assistant":
            normalized.append({"role": "assistant", "content": content})
        else:
            raise ValueError(f"Chat message {index} has an unsupported role.")
    return normalized


def generate_response(
    messages: Sequence[Mapping[str, str]],
    *,
    secrets: Mapping[str, object] | None = None,
) -> str:
    """Send messages to the configured provider and return its text response."""
    settings = load_ai_settings() if secrets is None else load_ai_settings(secrets)
    client_options: dict[str, str] = {"api_key": settings.api_key}
    if settings.provider == "groq":
        client_options["base_url"] = GROQ_BASE_URL

    client = OpenAI(**client_options)
    response = client.chat.completions.create(
        model=settings.model,
        messages=_normalize_messages(messages),
    )
    if not response.choices:
        raise RuntimeError("The AI provider returned no completion choices.")

    answer = response.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("The AI provider returned an empty answer.")
    return answer.strip()
