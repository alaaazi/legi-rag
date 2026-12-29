FROM node:24-slim AS web
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

FROM python:3.12-slim AS build
WORKDIR /app
RUN pip install --no-cache-dir uv==0.14.0
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project --all-extras
COPY src ./src
COPY --from=web /app/src/legi_rag/interfaces/web ./src/legi_rag/interfaces/web
RUN uv sync --locked --no-dev --no-editable --all-extras

FROM python:3.12-slim
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=build /app/.venv ./.venv
COPY supabase/migrations ./supabase/migrations
ENV PATH="/app/.venv/bin:$PATH" ENVIRONMENT=production PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
HEALTHCHECK CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=3)"]
CMD ["uvicorn", "--factory", "legi_rag.interfaces.api:create_app", "--host", "0.0.0.0", "--port", "8000"]
