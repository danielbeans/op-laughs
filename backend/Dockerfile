FROM ghcr.io/astral-sh/uv:0.13.16-python3.14-trixie-slim AS build
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

FROM python:3.14-slim-trixie
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=build /app/.venv .venv
COPY pyproject.toml ./
COPY migrations migrations
COPY op_laughs op_laughs
ENV PATH=/app/.venv/bin:$PATH PYTHONPATH=/app PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001
EXPOSE 8080
# One process per container; scale by adding containers. Release step: `alembic upgrade head`.
CMD ["uvicorn", "--factory", "op_laughs.main:create_app", "--host", "0.0.0.0", "--port", "8080", "--timeout-graceful-shutdown", "20"]
