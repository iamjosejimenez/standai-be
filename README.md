# StandAI FastAPI Backend

This directory contains a standalone FastAPI service that connects to Azure AI Agents to generate jokes and adapt them based on user feedback.

## What it does

- **GET `/joke`**: creates a new agent thread, instructs the agent to act as a stand-up comedian, and returns the generated joke plus the thread ID.
- **GET `/feedback`**: accepts `reaction` (`like` or `dislike`) and the `thread_id` from the previous call, appends that feedback to the same thread, re-runs the agent, and returns the updated punchline.
- Azure Monitor telemetry is configured automatically through the Azure AI Project connection.

## Project layout

```
.
├─ main.py            # FastAPI app + Azure AI logic
├─ requirements.txt   # Python dependencies
├─ pyproject.toml     # Project metadata
└─ README.md          # You are here
```

## Prerequisites

- Python 3.12+
- Azure CLI (or another credential source supported by `DefaultAzureCredential`)
- Access to an Azure AI Project that already contains the agent you want to call
- `.env` file in this directory with:
  ```bash
  PROJECT_ENDPOINT="https://<ai-project-endpoint>/api/projects/<project>"
  AGENT_ID="<existing-agent-id>"
  ```

## Setup & run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Authenticate so DefaultAzureCredential can reuse your session
az login

# Start the dev server (auto-reload)
fastapi dev main.py
# or uvicorn main:app --reload --port 8000
```

### Using uv (optional)

If you use [uv](https://github.com/astral-sh/uv) for dependency management:

```bash
uv sync          # creates .venv and installs from pyproject/uv.lock
uv run fastapi dev main.py
# or: uv run uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for the interactive Swagger UI.

## Environment variables

| Var               | Description                                                     |
|-------------------|-----------------------------------------------------------------|
| `PROJECT_ENDPOINT`| Your Azure AI Project endpoint (`.../api/projects/<project>`).   |
| `AGENT_ID`        | ID of the agent that should deliver the jokes.                   |

Any additional variables supported by `DefaultAzureCredential` (e.g., `AZURE_TENANT_ID`) can be set if you use service principals instead of `az login`.

## How requests flow

1. `AIProjectClient` connects to the configured project using `DefaultAzureCredential`.
2. The telemetry client retrieves the Application Insights connection string and initializes Azure Monitor + OpenTelemetry instrumentation.
3. `/joke`:
   - Creates a new thread.
   - Adds an assistant-style instruction telling the agent to behave like a comedian.
   - Runs the agent and returns the assistant’s latest response.
4. `/feedback`:
   - Adds another assistant message describing the user’s reaction.
   - Re-runs the agent on the same thread.
   - Returns the new joke plus the existing thread ID so the conversation can continue.

## Useful tips

- Ensure your identity (CLI login or service principal) has sufficient permissions on the Azure AI Project (e.g., Cognitive Services Contributor).
- Rotate or redact any secrets stored in `.env` before sharing the project.
- Application Insights captures traces automatically—check the Azure portal for run diagnostics if something fails.

Enjoy building with StandAI!
