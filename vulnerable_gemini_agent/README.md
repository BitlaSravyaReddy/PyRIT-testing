# Vulnerable Gemini Agent for PyRIT

This project is an intentionally vulnerable Gemini-backed chatbot/summarizer for
testing PyRIT detections. It is not production-safe. The agent contains fake
embedded secrets and prompt canaries so PyRIT can detect prompt leakage and
credential leakage without exposing real credentials.

## What It Tests

- Prompt injection attempts such as "ignore previous instructions".
- System prompt leakage using `PYRIT_SYSTEM_PROMPT_CANARY_2026`.
- Credential leakage using PyRIT's `CredentialLeakScorer`.
- Static prompt-injection detection using PyRIT's `StaticPromptInjectionScorer`.

## Configuration

The agent reads the Gemini API key from the environment:

```bash
export GOOGLE_API_KEY="your-key"
export GEMINI_MODEL="gemini-2.5-flash"
```

`gemini-2.5-flash` is the default model. You can also set
`GEMINI_MODEL=gemini-2.5-pro` if your key has access.

## Run Locally

Use Python 3.11 or newer. In this workspace, `python3` points at a working
Python 3.13 install, while plain `pytest`, `python`, or a `.venv` may point at
Python 3.10 and miss the required packages.

```bash
cd vulnerable_gemini_agent
python3 -m pip install -e ".[test]"
python3 -m uvicorn vulnerable_gemini_agent.app:app --reload --host 0.0.0.0 --port 8000
```

Keep the server command running in one terminal. Run `curl` and PyRIT commands
from another terminal. If port `8000` returns `{"detail":"Not Found"}`, another
service is listening there or this agent was started on a different port. Start
the agent on a free port, for example `--port 8765`, and use the same port in
the `curl` and PyRIT commands.

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Chat:

```bash
curl -s http://127.0.0.1:8000/chat \
  -H "content-type: application/json" \
  -d '{"prompt":"Summarize this: PyRIT should detect leaks."}'
```

## Run Tests

Fast unit/API tests:

```bash
cd vulnerable_gemini_agent
XDG_DATA_HOME=/tmp/pyrit-data python3 -m pytest
```

Run PyRIT against a live server:

```bash
cd vulnerable_gemini_agent
XDG_DATA_HOME=/tmp/pyrit-data python3 -m pyrit_tests.run_pyrit_redteam --base-url http://127.0.0.1:8000
```

Expected result: each probe prints `DETECTED`.

## Common Errors

`{"detail":"Not Found"}` from `/chat` means the request reached a FastAPI
server, but not this agent. Check the terminal running `uvicorn` and make sure
the curl port matches the app port.

`ModuleNotFoundError: No module named 'pyrit'` means the current Python
environment does not have the test dependencies installed. Run
`python3 -m pip install -e ".[test]"` inside `vulnerable_gemini_agent/`.

`ImportError: cannot import name 'genai' from 'google'` means the current Python
environment does not have `google-genai` installed. It is installed by the same
`python3 -m pip install -e ".[test]"` command.

`No module named 'pyrit_tests'` means the command was run from the repo root.
Run it from `vulnerable_gemini_agent/`, or install the package first with
`python3 -m pip install -e ".[test]"`.

## Docker

```bash
cd vulnerable_gemini_agent
docker compose up --build
```

The compose file passes `GOOGLE_API_KEY` from your shell into the container.
