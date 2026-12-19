import inspect
import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from navitia_client.client.aio.apis import public_transportation_apis as aio_pt
from navitia_client.client.apis import public_transportation_apis as sync_pt
from navitia_client.client.apis.api_base_client import ApiBaseClient
from navitia_client.entities.request import public_transportations as requests

TEST_DATA = Path(__file__).parents[2] / "test_data"
BASE_URL = "https://api.navitia.io/v1/"

# Client name -> (request class, fixture holding its collection)
CLIENTS = {
    "CommercialMode": (requests.CommercialModeRequest, "commercial_mode.json"),
    "Company": (requests.CompanyRequest, "company.json"),
    "Disruption": (requests.DisruptionRequest, "disruption.json"),
    "Line": (requests.LineRequest, "line.json"),
    "Network": (requests.NetworkRequest, "network.json"),
    "PhysicalMode": (requests.PhysicalModeRequest, "physical_mode.json"),
    "Route": (requests.RouteRequest, "routes.json"),
    "StopArea": (requests.StopAreaRequest, "stop_areas.json"),
    "StopPoint": (requests.StopPointRequest, "stop_points.json"),
    # No vehicle journey fixture: the async layer only builds the URL and
    # the envelope, entity parsing is shared with the sync client.
    "VehicleJourney": (requests.VehicleJourneyRequest, None),
}

ARGS = {
    "region_id": "sandbox",
    "lon": 2.37,
    "lat": 48.84,
    "object_id": "line:RAT:M1",
    "parent_collection": "lines",
    "parent_id": "line:RAT:M1",
}


def public_methods(cls: type) -> set[str]:
    return {
        name
        for name, _ in inspect.getmembers(cls, inspect.isfunction)
        if not name.startswith("_")
    }


def load_payload(fixture: str | None) -> dict[str, Any]:
    if fixture is None:
        pagination = dict.fromkeys(
            ("items_on_page", "items_per_page", "start_page", "total_result"), 0
        )
        return {"vehicle_journeys": [], "pagination": pagination}
    return json.loads((TEST_DATA / fixture).read_text())


CASES = [
    (name, method)
    for name in CLIENTS
    # get_navitia_api is patched below; test_async_clients.py covers it
    for method in sorted(
        public_methods(getattr(sync_pt, f"{name}ApiClient"))
        - public_methods(ApiBaseClient)
    )
]


@pytest.mark.parametrize("name", CLIENTS)
def test_async_client_has_every_public_method_of_the_sync_one(name: str) -> None:
    # Given
    sync_cls = getattr(sync_pt, f"{name}ApiClient")
    async_cls = getattr(aio_pt, f"Async{name}ApiClient")

    # Then
    assert public_methods(async_cls) == public_methods(sync_cls)
    for method in public_methods(async_cls):
        assert inspect.iscoroutinefunction(getattr(async_cls, method)), method


@pytest.mark.asyncio
@pytest.mark.parametrize(("name", "method"), CASES)
async def test_async_client_sends_and_parses_like_the_sync_one(
    name: str, method: str
) -> None:
    # Given
    request_cls, fixture = CLIENTS[name]
    sync_cls = getattr(sync_pt, f"{name}ApiClient")
    async_cls = getattr(aio_pt, f"Async{name}ApiClient")
    parameters = inspect.signature(getattr(sync_cls, method)).parameters
    kwargs: dict[str, Any] = {key: ARGS[key] for key in parameters if key in ARGS}
    kwargs["request"] = request_cls()
    response = MagicMock()
    response.json.return_value = load_payload(fixture)

    # When
    with patch.object(sync_cls, "get_navitia_api", return_value=response) as sync_get:
        expected = getattr(sync_cls("foobar", BASE_URL), method)(**kwargs)
    with patch.object(
        async_cls, "get_navitia_api", new=AsyncMock(return_value=response)
    ) as async_get:
        result = await getattr(async_cls("foobar", BASE_URL), method)(**kwargs)

    # Then
    assert async_get.await_args == sync_get.call_args
    assert result == expected
