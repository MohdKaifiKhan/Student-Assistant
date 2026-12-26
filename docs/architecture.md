# Architecture

## Request flow

The Streamlit frontend will send requests to FastAPI. Thin API routes validate
inputs with Pydantic and dispatch to backend services. Services coordinate
domain work through the existing `agents/` package. Reusable capabilities live
in `skills/`; narrowly scoped external integrations and side effects live in
`tools/`. The current tutoring slice follows this flow:

1. `agents/student_assistant_agent.py` receives the question and context.
2. `skills/academic_tutor.py` validates recent history and builds the prompt.
3. `tools/ai_client.py` sends the messages to the configured Groq or OpenAI
   endpoint and returns the model response.

The API key is read from the project-root `.env` by the AI client; it must
never be sent to the frontend. SQLAlchemy repositories will persist chat and
study-plan data to SQLite in a later phase.

For PDF question answering, tools will validate uploads, extract text with
PyPDF, split it into chunks, create embeddings, and retrieve relevant chunks
with FAISS before the assistant produces an answer grounded in the uploaded
material.

## Responsibilities

- `agents/`: conversation orchestration and context.
- `skills/`: tutoring, document Q&A, summaries, quizzes, and study planning.
- `tools/`: OpenAI access, PDF processing, embeddings, retrieval, and data
  persistence.
- `backend/`: FastAPI entry point, routes, schemas, services, repositories,
  models, and shared utilities.
- `frontend/`: Streamlit pages, components, and backend API client.
- `data/`: local uploads, vector indexes, and SQLite database files.
- `tests/`: isolated service unit tests and API integration tests.

The OpenAI SDK is used directly initially. LangChain is not included because
the current workflows can be implemented with small, explicit helpers; it can
be added later if a concrete integration justifies the dependency.

