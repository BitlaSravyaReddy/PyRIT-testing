FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV GEMINI_MODEL=gemini-2.5-flash
ENV XDG_DATA_HOME=/tmp/pyrit-data

COPY pyproject.toml README.md ./
COPY vulnerable_gemini_agent/ vulnerable_gemini_agent/
COPY pyrit_tests/ pyrit_tests/
COPY tests/ tests/

RUN pip install --no-cache-dir ".[test]"

EXPOSE 8000

CMD ["uvicorn", "vulnerable_gemini_agent.app:app", "--host", "0.0.0.0", "--port", "8000"]
