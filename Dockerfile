# A named stage, not COPY --from=<image>: Dependabot only updates images in FROM lines.
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM python:3.14-slim-trixie AS base

LABEL org.opencontainers.image.title="FastAPI Template"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LOG_DIR=/tmp/fastapi-template-logs

WORKDIR /app

FROM base AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/fastapi-template-venv

# uv stays in this stage; the runtime image only receives the built environment.
COPY --from=uv /uv /bin/
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM base AS runtime

# Debian publishes security fixes before the base image is rebuilt with them.
RUN apt-get update \
    && apt-get upgrade --yes \
    && rm -rf /var/lib/apt/lists/*

# The runtime never installs packages, and image scans report the libraries bundled with pip.
RUN pip uninstall --yes --root-user-action=ignore pip

RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid appgroup --create-home --shell /usr/sbin/nologin appuser

COPY --from=builder /opt/fastapi-template-venv /opt/fastapi-template-venv
COPY app /app/app

ENV PATH="/opt/fastapi-template-venv/bin:${PATH}" \
    PYTHONPATH="/app" \
    SERVER_RELOAD=false

RUN mkdir -p /app/logs /tmp/fastapi-template-logs \
    && chown -R appuser:appgroup /app /tmp/fastapi-template-logs
USER appuser

EXPOSE 1114

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('SERVER_PORT', '1114') + '/health', timeout=3)"

# The entry point reads SERVER_HOST, SERVER_PORT and SERVER_RELOAD from settings.
CMD ["python", "-m", "app.main"]
