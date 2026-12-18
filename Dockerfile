# syntax=docker/dockerfile:1

# ---- Stage 1: builder ------------------------------------------------------
# Installs dependencies into a virtual environment. Build tools and pip caches
# stay in this stage and never reach the final image.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install -r requirements.txt

# ---- Stage 2: runtime ------------------------------------------------------
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

# Build information, passed in by CI with --build-arg and shown on /version.
ARG APP_VERSION=0.0.0-dev
ARG GIT_SHA=unknown
ARG BUILD_TIME=unknown

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=$APP_VERSION \
    GIT_SHA=$GIT_SHA \
    BUILD_TIME=$BUILD_TIME \
    PORT=8000

LABEL org.opencontainers.image.source="https://github.com/Espinoza1285ORG/python-demo-app" \
      org.opencontainers.image.version=$APP_VERSION \
      org.opencontainers.image.revision=$GIT_SHA

# Install Debian security fixes released after the base image was built. The
# Trivy scan in CI fails on fixable HIGH/CRITICAL vulnerabilities, and the
# official image is not always rebuilt quickly.
# hadolint ignore=DL3005
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

# Run as an unprivileged user, never root. A fixed numeric UID lets Kubernetes
# verify "runAsNonRoot" without looking up names.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /srv
COPY --from=builder /opt/venv /opt/venv
COPY app/ ./app/

USER 10001
EXPOSE 8000

# Docker's own health check (Kubernetes uses the probes in k8s/ instead).
# python:slim has no curl, so use Python's standard library.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\", \"8000\")}/health', timeout=2)"]

CMD ["python", "-m", "app"]
