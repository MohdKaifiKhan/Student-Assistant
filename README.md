# AI Student Assistant Chatbot

An educational chatbot for academic questions, PDF-based question answering,
study summaries, quizzes, personalized study plans, and chat history.

## Project layout

This project stays in the existing workspace root and uses its existing
`agents/`, `skills/`, and `tools/` Python packages:

- `agents/`: orchestrates the student-assistant workflow and conversation.
- `skills/`: reusable academic capabilities such as tutoring, PDF Q&A,
  summarization, quiz generation, and study planning.
- `tools/`: focused integrations and deterministic operations such as OpenAI
  calls, PDF extraction, persistence, and vector retrieval.
- `backend/`: FastAPI application and backend service boundaries.
- `frontend/`: Streamlit UI and API client.
- `data/`: local uploads, FAISS indexes, and SQLite data.
- `tests/`: unit and API integration tests.
- `docs/`: architecture and setup guides.

See [agents.md](./agents.md) for the roles and contribution rules, and
[docs/architecture.md](./docs/architecture.md) for the request flow.

## Local setup (Windows PowerShell)

Create a Python 3.12 virtual environment and install the app and development
dependencies:

```powershell
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
```

For local development, copy `.env.example` to `.env` and add your provider API
key. Never commit `.env` or expose credentials.

Set `AI_PROVIDER=groq` and `GROQ_API_KEY` in `.env` to use the current Groq
configuration, or set `AI_PROVIDER=openai` and `OPENAI_API_KEY` for OpenAI.
The key is read only by `tools/ai_client.py`; the agent calls that tool and the
frontend must never receive the key.

## Run the browser app

From the project root in PowerShell:

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run frontend\app.py
```

Open the local URL Streamlit prints (by default `http://localhost:8501`). A
provider request is made only after you submit a question.

## Deploy on Streamlit Community Cloud

Push the project to
[MohdKaifiKhan/Student-Assistant](https://github.com/MohdKaifiKhan/Student-Assistant),
then create a Community Cloud app from the `main` branch using `frontend/app.py`
as the main file. Select Python 3.12 in the app's advanced settings to match the
tested runtime. Community Cloud installs the pinned runtime dependencies from
the root `requirements.txt`.

In the app's **Advanced settings > Secrets**, provide one provider configuration
as TOML. For Groq:

```toml
AI_PROVIDER = "groq"
GROQ_API_KEY = "your-provider-key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

Or use OpenAI:

```toml
AI_PROVIDER = "openai"
OPENAI_API_KEY = "your-provider-key"
OPENAI_MODEL = "gpt-4o-mini"
```

Do not put real keys in the repository. The app reads Community Cloud secrets
directly; local runs continue to use environment variables and `.env`.

## Current status

The first tutoring slice is implemented in `agents/`, `skills/`, and `tools/`,
and an interactive Streamlit chat page is available in `frontend/app.py`. It
includes starter prompts, subject selection, response feedback, a conversation
reset, theme-aware light/dark colors, and responsive mobile spacing. FastAPI
routes, PDF workflows, and persistent chat history remain for later phases.

