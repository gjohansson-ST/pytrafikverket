"""Tests for Trafikverket Ferry."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock, patch

import aiohttp
import pytest

from pytrafikverket.const import DATE_TIME_FORMAT
from pytrafikverket.exceptions import NoFerryFound
from pytrafikverket.filters import FieldFilter
from pytrafikverket.trafikverket_ferry import TrafikverketFerry

NOW = datetime(2030, 1, 2, 3, 4, 5, tzinfo=UTC)


@pytest.mark.parametrize(
    "method", ["async_get_next_ferry_stop", "async_get_next_ferry_stops"]
)
async def test_after_time_defaults_to_now(method: str) -> None:
    """Test departures are searched from the time of the call by default."""
    async with aiohttp.ClientSession() as session:
        ferry_api = TrafikverketFerry(session, "test_api_key")
        with (
            patch(
                "pytrafikverket.trafikverket.Trafikverket.async_make_request",
                AsyncMock(return_value=[]),
            ) as make_request,
            patch(
                "pytrafikverket.trafikverket_ferry.datetime",
                Mock(now=Mock(return_value=NOW)),
            ),
            pytest.raises(NoFerryFound),
        ):
            await getattr(ferry_api, method)("Ekerö")

    filters = make_request.call_args.args[4]
    departure_filter = next(
        f for f in filters if isinstance(f, FieldFilter) and f.name == "DepartureTime"
    )
    assert departure_filter.value == NOW.strftime(DATE_TIME_FORMAT)
