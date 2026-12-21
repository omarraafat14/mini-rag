FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS builder

WORKDIR /build

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    UV_PROJECT_ENVIRONMENT=/opt/venv

# Dependencies only, so this layer is reused until the lockfile changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project


FROM python:3.14-slim-trixie

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN useradd --create-home --uid 1000 app

COPY --from=builder /opt/venv /opt/venv
COPY src/ ./

# Uploaded files and the embedded Qdrant database are written here
RUN mkdir -p assets/files assets/database && chown -R app:app assets

USER app

EXPOSE 8000

# Keep a single worker: embedded Qdrant locks its directory to one process
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
