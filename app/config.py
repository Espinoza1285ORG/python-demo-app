"""Application settings, read from environment variables.

Keeping all configuration in environment variables (12-factor style) means the
same container image runs unchanged in dev and prod; only the variables differ.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

VALID_ENVS = {"local", "dev", "prod"}
VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    log_level: str
    app_version: str
    git_sha: str
    build_time: str
    port: int
    secret_key: str = field(default="", repr=False)  # repr=False keeps it out of logs


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Build Settings from a mapping (defaults to os.environ) and validate them."""
    env = os.environ if env is None else env

    app_env = env.get("APP_ENV", "local").lower()
    if app_env not in VALID_ENVS:
        raise ValueError(f"APP_ENV must be one of {sorted(VALID_ENVS)}, got {app_env!r}")

    log_level = env.get("LOG_LEVEL", "INFO").upper()
    if log_level not in VALID_LOG_LEVELS:
        raise ValueError(f"LOG_LEVEL must be one of {sorted(VALID_LOG_LEVELS)}, got {log_level!r}")

    port_raw = env.get("PORT", "8000")
    try:
        port = int(port_raw)
    except ValueError:
        raise ValueError(f"PORT must be a number, got {port_raw!r}") from None
    if not 1 <= port <= 65535:
        raise ValueError(f"PORT must be between 1 and 65535, got {port}")

    return Settings(
        app_name=env.get("APP_NAME", "python-demo-app"),
        app_env=app_env,
        log_level=log_level,
        app_version=env.get("APP_VERSION", "0.0.0-dev"),
        git_sha=env.get("GIT_SHA", "unknown"),
        build_time=env.get("BUILD_TIME", "unknown"),
        port=port,
        secret_key=env.get("APP_SECRET_KEY", ""),
    )
