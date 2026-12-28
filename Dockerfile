# ADR-003 NFR-004 SR-001: reproducible multi-stage runtime.
FROM node:24-bookworm-slim AS frontend-build
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN --mount=type=secret,id=ca NODE_EXTRA_CA_CERTS=/run/secrets/ca npm ci
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/src ./src
RUN npm run build

FROM python:3.14.11-slim-bookworm AS runtime
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /uvx /bin/
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 CALCULATOR_UI_DIR=/app/frontend/dist
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
COPY src ./src
RUN --mount=type=secret,id=ca if [ -f /run/secrets/ca ]; then export SSL_CERT_FILE=/run/secrets/ca; fi \
    && uv sync --locked --no-dev --no-editable \
    && groupadd --gid 10001 calculator \
    && useradd --uid 10001 --gid 10001 --no-create-home calculator
COPY --from=frontend-build /ui/dist ./frontend/dist
USER calculator
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 CMD ["/app/.venv/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=2).close()"]
CMD ["/app/.venv/bin/uvicorn", "calculator.main:app", "--host", "0.0.0.0", "--port", "8000"]
