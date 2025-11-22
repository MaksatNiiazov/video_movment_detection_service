# ============================================
# STAGE 1 — BUILDER
# ============================================
FROM python:3.12-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true

WORKDIR /app

# libs для opencv
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# poetry
RUN pip install --no-cache-dir poetry

COPY pyproject.toml poetry.lock* ./
RUN poetry install --no-root --no-interaction

COPY fastapi_app ./fastapi_app


# ============================================
# STAGE 2 — FINAL RUNTIME
# ============================================
FROM python:3.12-bookworm AS final

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# system dependencies for OpenCV at runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# переносим виртуальное окружение
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/fastapi_app ./fastapi_app

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

CMD ["sh", "-c", "alembic -c fastapi_app/alembic.ini upgrade head && uvicorn fastapi_app.main:app --host 0.0.0.0 --port 8000"]
