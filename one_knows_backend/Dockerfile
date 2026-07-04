FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev

COPY one_knows_backend ./one_knows_backend

ENV PATH="/app/.venv/bin:$PATH"
WORKDIR /app/one_knows_backend

EXPOSE 8000

CMD ["sh", "-c", "uv run --project /app python seed.py && uv run --project /app uvicorn app.main:app --host 0.0.0.0 --port 8000"]
