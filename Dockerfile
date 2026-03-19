# Этап сборки (builder)
FROM python:3.13.7-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --no-dev --locked --no-editable --no-install-project && uv cache clean

COPY . ./src/

FROM python:3.13-slim AS runtime


WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src/ ./

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app"

EXPOSE 8000

CMD ["python", "main.py"]
