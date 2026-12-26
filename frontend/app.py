"""Streamlit interface for the AI student assistant."""

import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import streamlit as st
from openai import OpenAIError
from streamlit.errors import StreamlitSecretNotFoundError

REPOSITORY_ROOT = str(Path(__file__).resolve().parents[1])
if not sys.path or sys.path[0] != REPOSITORY_ROOT:
    if REPOSITORY_ROOT in sys.path:
        sys.path.remove(REPOSITORY_ROOT)
    sys.path.insert(0, REPOSITORY_ROOT)

from agents.student_assistant_agent import StudentAssistantAgent
from tools.ai_client import generate_response

STARTER_PROMPTS = (
    (
        "💡 Explain a concept",
        "Explain photosynthesis in simple steps and give me an everyday analogy.",
    ),
    (
        "🧠 Help me practice",
        "Quiz me on fractions one question at a time.",
    ),
    (
        "🔎 Break down a topic",
        "Explain Newton's laws using an example from everyday life.",
    ),
)


@st.cache_resource
def _get_agent() -> StudentAssistantAgent:
    """Reuse the lightweight agent object across Streamlit reruns."""
    return StudentAssistantAgent(completion=_complete_with_streamlit_secrets)


def _complete_with_streamlit_secrets(
    messages: Sequence[Mapping[str, str]],
) -> str:
    """Use Community Cloud secrets while retaining local .env configuration."""
    try:
        secrets = st.secrets
    except StreamlitSecretNotFoundError:
        secrets = None
    return generate_response(messages, secrets=secrets)


def _queue_prompt(prompt: str) -> None:
    """Place a starter prompt in the chat box for the student to edit."""
    st.session_state["pending_question"] = prompt


def _apply_pending_prompt() -> None:
    """Populate the chat input before Streamlit creates its widget."""
    if "pending_question" in st.session_state:
        st.session_state["chat_input"] = st.session_state.pop("pending_question")


def _add_styles() -> None:
    """Apply responsive colors that follow the browser's preferred theme."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: light;
            --app-bg: #f6f8fc;
            --surface-bg: #ffffff;
            --surface-soft: #edf4ff;
            --surface-hover: #f1f6ff;
            --border-color: #d7e0ec;
            --text-primary: #172033;
            --text-muted: #526176;
            --accent: #1d4ed8;
            --accent-contrast: #ffffff;
            --glow-color: rgba(59, 130, 246, 0.12);
        }
        @media (prefers-color-scheme: dark) {
            :root {
                color-scheme: dark;
                --app-bg: #0b1020;
                --surface-bg: #121a2b;
                --surface-soft: #17243a;
                --surface-hover: #1b2b45;
                --border-color: #2b3a50;
                --text-primary: #e7edf7;
                --text-muted: #a9b5c8;
                --accent: #93c5fd;
                --accent-contrast: #0b1020;
                --glow-color: rgba(59, 130, 246, 0.16);
            }
        }
        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: var(--app-bg);
            color: var(--text-primary);
        }
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(ellipse at 12% 0%, var(--glow-color), transparent 40%),
                var(--app-bg);
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        [data-testid="stSidebar"] {
            background: var(--surface-bg);
            border-right: 1px solid var(--border-color);
        }
        [data-testid="stMarkdownContainer"] {
            color: var(--text-primary);
        }
        [data-testid="stCaptionContainer"] {
            color: var(--text-muted);
        }
        .block-container {
            max-width: 980px;
            padding-top: 2rem;
            padding-bottom: 7rem;
        }
        .hero-card {
            padding: 1.5rem 1.7rem;
            border: 1px solid var(--border-color);
            border-radius: 20px;
            background: linear-gradient(
                120deg,
                var(--surface-soft),
                var(--surface-bg) 78%
            );
            color: var(--text-primary);
            margin: 0.5rem 0 1.5rem;
        }
        .hero-card h1 {
            color: var(--text-primary);
            font-size: clamp(1.8rem, 4vw, 2.7rem);
            line-height: 1.15;
        }
        .hero-card p {
            color: var(--text-muted);
            margin-bottom: 0;
        }
        .eyebrow {
            color: var(--accent);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        [data-testid="stBottom"] > div {
            background: var(--app-bg);
            border-top: 1px solid var(--border-color);
        }
        [data-testid="stChatInput"] {
            background: var(--surface-bg);
            border: 1px solid var(--border-color);
            border-radius: 14px;
            box-shadow: 0 8px 28px rgba(15, 23, 42, 0.12);
        }
        [data-testid="stChatInput"] textarea {
            background: transparent;
            color: var(--text-primary);
            caret-color: var(--accent);
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: var(--text-muted);
            opacity: 1;
        }
        [data-testid="stChatInput"] button {
            border: 0 !important;
            border-radius: 10px;
            opacity: 1 !important;
        }
        [data-testid="stChatInput"] button:not(:disabled) {
            background-color: var(--accent) !important;
            color: var(--accent-contrast) !important;
        }
        [data-testid="stChatInput"] button:disabled {
            background-color: var(--surface-hover) !important;
            color: var(--text-muted) !important;
            opacity: 1 !important;
        }
        [data-testid="stChatInput"] button svg {
            color: inherit !important;
            fill: currentColor !important;
        }
        [data-testid="stSelectbox"] [role="combobox"] {
            background: var(--surface-bg);
            color: var(--text-primary);
            border-color: var(--border-color);
        }
        div.stButton > button {
            min-height: 3.2rem;
            border-radius: 12px;
            border: 1px solid var(--border-color);
            background: var(--surface-bg);
            color: var(--text-primary);
            text-align: left;
            transition: border-color 120ms ease, transform 120ms ease;
        }
        div.stButton > button:hover {
            border-color: var(--accent);
            background: var(--surface-hover);
            color: var(--accent);
            transform: translateY(-1px);
        }
        @media (max-width: 640px) {
            .block-container {
                max-width: 100%;
                padding: 1rem 0.8rem 5.5rem;
            }
            .hero-card {
                padding: 1.1rem 1.2rem;
                border-radius: 16px;
            }
            [data-testid="stHorizontalBlock"] {
                gap: 0.5rem;
            }
            div.stButton > button {
                font-size: 0.85rem;
                padding: 0.55rem 0.65rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Render a chat page backed by the student assistant agent."""
    st.set_page_config(
        page_title="AI Student Assistant",
        page_icon="📚",
        layout="wide",
    )
    _add_styles()
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    with st.sidebar:
        st.title("📚 Study assistant")
        st.caption("A friendly place to learn, one question at a time.")
        subject = st.selectbox(
            "Subject",
            ("General", "Mathematics", "Science", "History", "English", "Other"),
        )
        st.divider()
        if st.button("＋ New conversation", use_container_width=True):
            st.session_state["messages"] = []
            st.rerun()
        st.markdown("#### Try asking about")
        st.markdown(
            "- A concept you find confusing\n"
            "- A worked example\n"
            "- A topic you want to practice"
        )
        st.divider()
        st.caption("Chats stay in this browser session and are not saved yet.")

    st.markdown(
        """
        <div class="hero-card">
            <div class="eyebrow">Your personal study partner</div>
            <h1>What are you learning today?</h1>
            <p>Ask a question, choose a starter, and explore the answer together.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for index, message in enumerate(st.session_state["messages"]):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                st.feedback("thumbs", key=f"feedback_{index}")

    if not st.session_state["messages"]:
        st.markdown("**Not sure where to start?** Choose a prompt or write your own.")
        prompt_columns = st.columns(3)
        for column, (label, prompt) in zip(prompt_columns, STARTER_PROMPTS):
            with column:
                st.button(
                    label,
                    key=f"starter_{label}",
                    use_container_width=True,
                    on_click=_queue_prompt,
                    args=(prompt,),
                )

    _apply_pending_prompt()
    question = st.chat_input(
        "Ask about a concept, homework problem, or study topic...",
        key="chat_input",
    )
    if not question or not question.strip():
        return

    with st.chat_message("user"):
        st.markdown(question)

    try:
        with st.spinner("Thinking..."):
            answer = _get_agent().answer(
                question=question,
                subject=None if subject == "General" else subject,
                history=st.session_state["messages"],
            )
    except (OpenAIError, RuntimeError, TypeError, ValueError) as error:
        st.error(f"Could not generate a response: {error}")
        return

    st.session_state["messages"].append({"role": "user", "content": question})
    st.session_state["messages"].append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
        st.feedback(
            "thumbs",
            key="feedback_{}".format(len(st.session_state["messages"]) - 1),
        )


if __name__ == "__main__":
    main()
