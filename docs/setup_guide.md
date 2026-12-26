# Setup guide

The project targets Python 3.12. From the project root in PowerShell:

```powershell
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
```

For local development, copy `.env.example` to `.env` and set the matching
provider key. Keep `.env` private; `.env.example` contains only configuration
names and non-secret defaults.

## Streamlit Community Cloud

Push the project to
[MohdKaifiKhan/Student-Assistant](https://github.com/MohdKaifiKhan/Student-Assistant)
and deploy `frontend/app.py` from the `main` branch. Select Python 3.12 in the
app's advanced settings. The root `requirements.txt` contains only the pinned
dependencies used by the deployed tutoring app.

In **Advanced settings > Secrets**, paste the provider configuration from the
Community Cloud section in the README. The frontend reads `st.secrets` on
Community Cloud and falls back to environment variables/`.env` for local use.
Never commit API credentials.

