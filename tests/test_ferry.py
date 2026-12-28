"""Tests for Trafikverket Ferry."""

from datetime import datetime

import aiohttp
import pytest
from aiointercept import aiointercept
from lxml import etree

from pytrafikverket.const import API_URL
from pytrafikverket.exceptions import NoFerryFound
from pytrafikverket.trafikverket_ferry import TrafikverketFerry

EMPTY_RESPONSE = "<RESPONSE><RESULT></RESULT></RESPONSE>"


@pytest.mark.allow_hosts(["127.0.0.1"])
@pytest.mark.parametrize(
    "method", ["async_get_next_ferry_stop", "async_get_next_ferry_stops"]
)
async def test_after_time_defaults_to_now(method: str, mock_http: aiointercept) -> None:
    """Test departures are searched from the time of the call by default."""
    mock_http.post(API_URL, body=EMPTY_RESPONSE, status=200)

    async with aiohttp.ClientSession() as session:
        ferry_api = TrafikverketFerry(session, "test_api_key")
        before = datetime.now()
        with pytest.raises(NoFerryFound):
            await getattr(ferry_api, method)("Ekerö")
        after = datetime.now()

    _, request = mock_http.ordered_requests[0]
    assert request.captured_body is not None
    departure_time = etree.fromstring(request.captured_body).xpath(
        "/REQUEST/QUERY/FILTER/GTE[@name='DepartureTime']/@value"
    )
    assert len(departure_time) == 1
    assert before <= datetime.fromisoformat(str(departure_time[0])) <= after
