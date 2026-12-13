import asyncio
import logging

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core.logging import add_request_id
from app.core.request_context import attach_request_id

pytestmark = pytest.mark.component


async def test_log_records_carry_the_id_of_their_own_request(caplog: pytest.LogCaptureFixture) -> None:
    app = FastAPI()
    app.state.request_id_header = "X-Request-ID"
    app.middleware("http")(attach_request_id)

    @app.get("/async/{name}")
    async def async_route(name: str) -> None:
        await asyncio.sleep(0)
        logging.getLogger("test").info(name)

    @app.get("/sync/{name}")
    def sync_route(name: str) -> None:
        logging.getLogger("test").info(name)

    caplog.handler.addFilter(add_request_id)
    with caplog.at_level(logging.INFO, logger="test"):
        logging.getLogger("test").info("outside")
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await asyncio.gather(
                *(
                    client.get(f"/{kind}/{kind}-{number}", headers={"X-Request-ID": f"{kind}-{number}"})
                    for kind in ("async", "sync")
                    for number in range(3)
                )
            )
    caplog.handler.removeFilter(add_request_id)

    records = [record for record in caplog.records if record.name == "test"]
    assert len(records) == 7
    for record in records:
        expected = None if record.getMessage() == "outside" else record.getMessage()
        assert getattr(record, "request_id", None) == expected
