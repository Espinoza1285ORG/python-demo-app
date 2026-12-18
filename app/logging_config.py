"""Structured (JSON) logging to stdout.

Containers should log to stdout; Kubernetes and Azure Monitor collect it from
there. One JSON object per line is easy to search and filter later.
"""

import json
import logging
import sys
from datetime import datetime, timezone

# Fields we attach to request log records via `extra=`.
EXTRA_FIELDS = ("method", "path", "status", "duration_ms", "client")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in EXTRA_FIELDS:
            if hasattr(record, field):
                entry[field] = getattr(record, field)
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
    # Our middleware already logs each request, so silence uvicorn's duplicate access log.
    logging.getLogger("uvicorn.access").disabled = True
