"""Prompt and conversation helpers for academic tutoring."""

from collections.abc import Mapping, Sequence
from typing import Literal, TypedDict


class ChatMessage(TypedDict):
    """A message accepted by the AI completion tool."""

    role: Literal["system", "user", "assistant"]
    content: str


MAX_HISTORY_MESSAGES = 12


def build_tutor_messages(
    question: str,
    subject: str | None = None,
    history: Sequence[Mapping[str, str]] = (),
) -> list[ChatMessage]:
    """Create validated, student-friendly prompts with recent conversation context."""
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question must not be empty.")

    cleaned_subject: str | None = None
    if subject is not None:
        cleaned_subject = subject.strip()
        if not cleaned_subject:
            raise ValueError("Subject must not be empty when provided.")

    messages: list[ChatMessage] = [
        {
            "role": "system",
            "content": (
                "You are a patient academic tutor. Explain ideas clearly at the "
                "student's level, use examples when helpful, and encourage "
                "understanding rather than only giving answers. If a question is "
                "ambiguous, ask a brief clarifying question. Be honest when unsure."
            ),
        }
    ]

    for index, message in enumerate(history[-MAX_HISTORY_MESSAGES:]):
        role = message.get("role")
        content = message.get("content")
        if role not in ("user", "assistant"):
            raise ValueError(
                f"Conversation message {index} must have role 'user' or 'assistant'."
            )
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"Conversation message {index} must have non-empty text.")
        if role == "user":
            messages.append({"role": "user", "content": content.strip()})
        else:
            messages.append({"role": "assistant", "content": content.strip()})

    if cleaned_subject is not None:
        cleaned_question = f"Subject: {cleaned_subject}\n\nQuestion: {cleaned_question}"
    messages.append({"role": "user", "content": cleaned_question})
    return messages
