import logging

import pytest
from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel

from app.api.app import create_app

HEADERS = {"X-Request-ID": "error-test", "Origin": "http://localhost:3000"}


class Login(BaseModel):
    attempts: int


@pytest.fixture
def client() -> AsyncClient:
    app: FastAPI = create_app()

    @app.get("/denied")
    async def denied() -> None:
        raise HTTPException(401, detail="Sign in first.", headers={"WWW-Authenticate": "Bearer"})

    @app.get("/structured")
    async def structured() -> None:
        raise HTTPException(409, detail={"conflicts": ["a", "b"]})

    @app.get("/unchanged")
    async def unchanged() -> None:
        raise HTTPException(304)

    @app.post("/login")
    async def login(body: Login) -> Login:
        return body

    @app.get("/crash")
    async def crash() -> None:
        raise RuntimeError("database password is hunter2")

    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=HEADERS)


@pytest.mark.parametrize(
    ("method", "path", "status", "expected", "header"),
    [
        ("GET", "/missing", 404, {"title": "Not Found", "detail": "Not Found"}, None),
        ("DELETE", "/health", 405, {"title": "Method Not Allowed", "detail": "Method Not Allowed"}, ("Allow", "GET")),
        ("GET", "/denied", 401, {"title": "Unauthorized", "detail": "Sign in first."}, ("WWW-Authenticate", "Bearer")),
        ("GET", "/structured", 409, {"title": "Conflict", "errors": {"conflicts": ["a", "b"]}}, None),
    ],
)
async def test_http_errors_are_problem_details(
    client: AsyncClient,
    method: str,
    path: str,
    status: int,
    expected: dict[str, object],
    header: tuple[str, str] | None,
) -> None:
    response = await client.request(method, path)

    assert response.status_code == status
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.json() == {"type": "about:blank", "status": status, "request_id": "error-test", **expected}
    if header is not None:
        assert response.headers[header[0]] == header[1]


async def test_status_without_a_body_stays_empty(client: AsyncClient) -> None:
    response = await client.get("/unchanged")

    assert response.status_code == 304
    assert response.content == b""


async def test_validation_error_lists_fields_without_echoing_input(client: AsyncClient) -> None:
    response = await client.post("/login", json={"attempts": "hunter2"})

    assert response.status_code == 422
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.json()["errors"] == [
        {
            "type": "int_parsing",
            "loc": ["body", "attempts"],
            "msg": "Input should be a valid integer, unable to parse string as an integer",
        }
    ]
    assert "hunter2" not in response.text


async def test_unexpected_error_is_logged_and_hidden(client: AsyncClient, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.ERROR, logger="app.api.errors"):
        response = await client.get("/crash")

    assert response.status_code == 500
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.json() == {
        "type": "about:blank",
        "title": "Internal Server Error",
        "status": 500,
        "detail": "The server could not process the request.",
        "request_id": "error-test",
    }
    # Browsers can only read the response when it passed through the CORS middleware.
    assert response.headers["Access-Control-Allow-Origin"] == "*"
    assert response.headers["X-Request-ID"] == "error-test"
    assert "database password is hunter2" in caplog.text


async def test_openapi_documents_the_error_shape(client: AsyncClient) -> None:
    paths = (await client.get("/openapi.json")).json()["paths"]

    for path in ("/api/v1/health", "/login"):
        for operation in paths[path].values():
            assert set(operation["responses"]) == {"200", "default"}
            schema = operation["responses"]["default"]["content"]["application/problem+json"]["schema"]
            assert {"type", "title", "status", "request_id"} <= set(schema["properties"])
