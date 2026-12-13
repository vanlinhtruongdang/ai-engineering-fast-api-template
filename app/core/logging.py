import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

import colorlog

from app.core.config import get_logging_settings
from app.core.request_context import request_id_context

_LOGGING_CONFIGURED = False
_STANDARD = {*vars(logging.makeLogRecord({})), "message", "asctime", "color_message"}
# At DEBUG these log request and response bodies, which can hold prompts, source text or credentials.
_QUIET = ("watchfiles", "httpx", "httpcore", "urllib3")


class JsonFormatter(logging.Formatter):
    """Render log records as single-line JSON without external dependencies, with `extra` fields and tracebacks."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        entry |= {key: value for key, value in vars(record).items() if key not in _STANDARD}
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str)


def add_request_id(record: logging.LogRecord) -> bool:
    """Add the current request ID to a record; records written outside a request stay unchanged."""

    if request_id := request_id_context.get():
        record.request_id = request_id
    return True


def configure_logging() -> None:
    global _LOGGING_CONFIGURED

    if _LOGGING_CONFIGURED:
        return

    settings = get_logging_settings()
    log_dir = Path(settings.dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(settings.level.upper())
    root.handlers.clear()
    for name in _QUIET:
        logging.getLogger(name).setLevel(logging.WARNING)

    console_formatter: logging.Formatter = colorlog.ColoredFormatter(
        "%(log_color)s%(levelname)s%(reset)s | %(asctime)s | %(name)s | %(request_id)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        defaults={"request_id": "-"},
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        },
    )
    if settings.json_logs:
        console_formatter = JsonFormatter()

    file_formatter: logging.Formatter = logging.Formatter(
        "%(levelname)s | %(asctime)s | %(name)s | %(request_id)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        defaults={"request_id": "-"},
    )
    if settings.json_logs:
        file_formatter = JsonFormatter()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)
    console_handler.addFilter(add_request_id)
    root.addHandler(console_handler)

    rotating_file = RotatingFileHandler(
        log_dir / settings.file,
        maxBytes=settings.max_bytes,
        backupCount=settings.backup_count,
        encoding="utf-8",
    )
    rotating_file.setFormatter(file_formatter)
    rotating_file.addFilter(add_request_id)
    root.addHandler(rotating_file)

    _LOGGING_CONFIGURED = True


__all__ = ["add_request_id", "configure_logging"]
