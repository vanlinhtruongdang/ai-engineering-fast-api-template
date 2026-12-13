import logging
from collections.abc import Awaitable, Callable, Mapping
from http.client import responses
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.utils import is_body_allowed_for_status_code
from starlette.exceptions import HTTPException

from app.schemas.problem import ProblemDetails

logger = logging.getLogger(__name__)

MEDIA_TYPE = "application/problem+json"
# "default" also replaces the 422 response that FastAPI documents with its own error shape.
ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    "default": {
        "description": "Error",
        "content": {MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}},
    }
}


def _problem(
    request: Request,
    status: int,
    *,
    detail: str | None = None,
    errors: Any = None,  # noqa: ANN401
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    problem = ProblemDetails(
        title=responses.get(status, "Error"),
        status=status,
        detail=detail,
        request_id=request.state.request_id,
        errors=errors,
    )
    return JSONResponse(
        problem.model_dump(mode="json", exclude_none=True),
        status_code=status,
        headers=headers,
        media_type=MEDIA_TYPE,
    )


async def _handle_http_exception(request: Request, exc: HTTPException) -> Response:
    if not is_body_allowed_for_status_code(exc.status_code):
        return Response(status_code=exc.status_code, headers=exc.headers)
    if isinstance(exc.detail, str):
        return _problem(request, exc.status_code, detail=exc.detail, headers=exc.headers)
    return _problem(request, exc.status_code, errors=exc.detail, headers=exc.headers)


async def _handle_validation_error(request: Request, exc: RequestValidationError) -> Response:
    # "input" and "ctx" stay out of the response because they can hold credentials or personal data.
    errors = [{key: error[key] for key in ("type", "loc", "msg")} for error in exc.errors()]
    return _problem(request, 422, detail="The request is not valid.", errors=errors)


async def _handle_unexpected_error(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled exception")
        return _problem(request, 500, detail="The server could not process the request.")


def add_error_handling(app: FastAPI) -> None:
    """Return every REST error as problem details. Call before adding the CORS and request ID middleware."""

    app.exception_handler(HTTPException)(_handle_http_exception)
    app.exception_handler(RequestValidationError)(_handle_validation_error)
    # An exception handler for Exception would run outside the CORS and request ID middleware,
    # so browsers could not read the response and it would carry no request ID.
    app.middleware("http")(_handle_unexpected_error)


__all__ = ["ERROR_RESPONSES", "add_error_handling"]
