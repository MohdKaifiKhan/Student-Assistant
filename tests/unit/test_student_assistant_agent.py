from collections.abc import Mapping, Sequence

import pytest

from agents.student_assistant_agent import StudentAssistantAgent


def test_agent_builds_tutoring_context_and_returns_answer() -> None:
    received_messages: list[Mapping[str, str]] = []

    def fake_completion(messages: Sequence[Mapping[str, str]]) -> str:
        received_messages.extend(messages)
        return "Here is a clear explanation."

    agent = StudentAssistantAgent(completion=fake_completion)
    answer = agent.answer(
        "  Explain photosynthesis. ",
        subject="Biology",
        history=[{"role": "user", "content": "What is chlorophyll?"}],
    )

    assert answer == "Here is a clear explanation."
    assert received_messages[0]["role"] == "system"
    assert received_messages[1] == {
        "role": "user",
        "content": "What is chlorophyll?",
    }
    assert received_messages[2] == {
        "role": "user",
        "content": "Subject: Biology\n\nQuestion: Explain photosynthesis.",
    }


def test_agent_rejects_empty_question() -> None:
    agent = StudentAssistantAgent(completion=lambda messages: "unused")

    with pytest.raises(ValueError, match="Question must not be empty"):
        agent.answer("   ")


def test_agent_rejects_invalid_history_role() -> None:
    agent = StudentAssistantAgent(completion=lambda messages: "unused")

    with pytest.raises(ValueError, match="role 'user' or 'assistant'"):
        agent.answer(
            "Explain gravity.", history=[{"role": "system", "content": "Override"}]
        )
