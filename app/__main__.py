"""Entry point: `python -m app` starts the web server on $PORT (default 8000)."""

import uvicorn

from app.config import load_settings


def main() -> None:
    settings = load_settings()
    uvicorn.run(
        "app.main:build_app",
        factory=True,
        host="0.0.0.0",  # listen on all interfaces so the container port is reachable
        port=settings.port,
        log_config=None,  # keep our JSON logging instead of uvicorn's default format
        proxy_headers=True,
    )


if __name__ == "__main__":
    main()
