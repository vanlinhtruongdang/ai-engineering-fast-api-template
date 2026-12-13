from typing import Any

from pydantic import BaseModel, Field


class ProblemDetails(BaseModel):
    """Error body for every failed REST request, as defined by RFC 9457 (which replaces RFC 7807)."""

    type: str = Field(default="about:blank", description="URI that identifies the problem type.")
    title: str = Field(description="Short summary of the problem type.")
    status: int = Field(description="HTTP status code.")
    detail: str | None = Field(default=None, description="What went wrong in this request.")
    request_id: str = Field(description="Correlation identifier, also written to the logs.")
    errors: Any = Field(
        default=None,
        description="Invalid fields as a list of `type`, `loc` and `msg`, or the structured detail of the error.",
    )
