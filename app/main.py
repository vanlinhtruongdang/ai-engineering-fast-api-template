import uvicorn
from fastapi import FastAPI

from app.api.app import create_app
from app.core import get_settings
from app.core.logging import configure_logging

# Before the app and in every reload child, so uvicorn's own lines use the same handlers as the app's.
configure_logging()
app: FastAPI = create_app()


def run() -> None:
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.server_reload,
        reload_excludes=["logs/*", "*.log", ".venv/*", "dist/*", "build/*"],
        # uvicorn's loggers then propagate to the root handlers configure_logging installed.
        log_config=None,
    )


if __name__ == "__main__":
    run()


__all__ = ["app", "run"]
