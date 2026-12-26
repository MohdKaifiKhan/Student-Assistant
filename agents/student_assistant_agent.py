"""Conversation orchestration for the AI student assistant."""

from collections.abc import Callable, Mapping, Sequence

from skills.academic_tutor import ChatMessage, build_tutor_messages
from tools.ai_client import generate_response

CompletionFunction = Callable[[Sequence[Mapping[str, str]]], str]


class StudentAssistantAgent:
    """Build tutoring context and delegate language generation to an AI tool."""

    def __init__(self, completion: CompletionFunction | None = None) -> None:
        self._completion = completion or generate_response

    def answer(
        self,
        question: str,
        subject: str | None = None,
        history: Sequence[Mapping[str, str]] = (),
    ) -> str:
        """Answer one student question using the tutoring skill and chat history."""
        messages: list[ChatMessage] = build_tutor_messages(
            question=question,
            subject=subject,
            history=history,
        )
        answer = self._completion(messages)
        if not answer.strip():
            raise RuntimeError("The student assistant received an empty answer.")
        return answer.strip()
