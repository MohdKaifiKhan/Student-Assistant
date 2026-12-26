# AI Student Assistant: agent guide

## Project goal

Build a student-friendly assistant that explains academic concepts clearly and
supports document Q&A, summaries, quizzes, study plans, and conversation
history.

## Keep the existing package layout

- `agents/` coordinates multi-step assistant behavior and conversation context.
  `agents/student_assistant_agent.py` builds the tutoring conversation and
  delegates generation; keep domain workflow here rather than embedding it in
  the UI or API routes.
- `skills/` contains reusable educational capabilities. Keep each skill
  focused, validate inputs, and return predictable results that can be tested.
  `skills/academic_tutor.py` currently builds tutoring prompts and validates
  recent conversation history.
- `tools/` contains narrow integrations and side effects: AI provider access,
  PDF parsing, embeddings/vector search, and persistence.
  `tools/ai_client.py` reads provider configuration from `.env` and is the only
  module in this slice that calls the model API. Keep external dependencies
  mockable in tests.
- `backend/` exposes the application through FastAPI. Routes validate and
  dispatch; they should not own business logic.
- `frontend/` contains the Streamlit interface and its API client.

## Engineering rules

- Preserve the existing `agents/`, `skills/`, and `tools/` directories; do not
  create a second nested project root.
- Use type hints, clear boundaries, and explicit error handling.
- Read secrets from environment configuration only. Never log or commit API
  keys, `.env`, uploaded study materials, databases, or vector indexes.
- Keep provider selection explicit with `AI_PROVIDER=groq` or
  `AI_PROVIDER=openai`; put the matching `GROQ_API_KEY` or `OPENAI_API_KEY` in
  the project-root `.env`. Never put keys in `agents/`, `skills/`, `tools/`, or
  frontend code.
- Validate PDF type and size before processing. Ground document answers in
  retrieved passages and say when the source does not contain the answer.
- Mock OpenAI and other external services in unit tests; do not make real API
  calls from tests.
- Add focused tests for behavior being introduced. Run the smallest relevant
  test and lint checks before expanding validation.
- Keep each requested development phase incremental. Do not start a later
  phase until the current phase has been verified and the user confirms.

