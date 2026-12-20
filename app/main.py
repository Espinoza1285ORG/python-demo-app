"""FastAPI application: homepage, health check and version endpoints."""

import logging
import time

from fastapi import FastAPI, Request

from app.config import Settings, load_settings
from app.logging_config import configure_logging

logger = logging.getLogger("app")

# Health checks run every few seconds; logging each one would flood the logs.
QUIET_PATHS = {"/health"}


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory. Tests pass their own Settings; production reads the environment."""
    settings = settings or load_settings()

    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.state.settings = settings

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        level = logging.DEBUG if request.url.path in QUIET_PATHS else logging.INFO
        logger.log(
            level,
            "request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
                "client": request.client.host if request.client else None,
            },
        )
        return response

    @app.get("/")
    def home() -> dict:
        return {
            "message": f"Hello from {settings.app_name}!",
            "environment": settings.app_env,
            "secret_loaded": bool(settings.secret_key),  # never the value itself
        }

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/version")
    def version() -> dict:
        return {
            "version": settings.app_version,
            "git_sha": settings.git_sha,
            "build_time": settings.build_time,
        }

    return app


def build_app() -> FastAPI:
    settings = load_settings()
    configure_logging(settings.log_level)
    logger.info(
        "starting %s version %s in %s", settings.app_name, settings.app_version, settings.app_env
    )
    return create_app(settings)
