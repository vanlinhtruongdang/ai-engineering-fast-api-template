import re
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from uuid import uuid4

from fastapi import Request, Response

request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)


async def attach_request_id(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Attach a correlation identifier, replacing a client value that is unsafe to write to logs."""

    header_name = request.app.state.request_id_header
    request_id = request.headers.get(header_name, "")
    if re.fullmatch(r"[\x21-\x7e]{1,128}", request_id) is None:
        request_id = str(uuid4())
    request.state.request_id = request_id
    # Not reset: every request sets its own ID, and uvicorn logs access and unhandled exceptions after this returns.
    request_id_context.set(request_id)
    response = await call_next(request)
    response.headers[header_name] = request_id
    return response


__all__ = ["attach_request_id", "request_id_context"]
