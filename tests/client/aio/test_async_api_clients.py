import importlib
import inspect
import json
import re
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from navitia_client.client.aio.apis.api_base_client import AsyncApiBaseClient
from navitia_client.client.apis.api_base_client import ApiBaseClient

TEST_DATA = Path(__file__).parents[2] / "test_data"

# Top-level API module -> fixture its methods parse.
FIXTURES = {
    "access_point_apis": "access_points",
    "arrival_apis": "arrivals",
    "contributors_apis": "contributors",
    "coverage_apis": "coverage",
    "datasets_apis": "datasets",
    "departure_apis": "departures",
    "direct_stop_point_apis": "direct_stop_points",
    "equipment_report_apis": "equipment_reports",
    "freefloatings_nearby_apis": "freefloatings_nearby",
    "inverted_geocoding_apis": "inverted_geocoding",
    "isochrone_apis": "isochrones",
    "journeys_apis": "journeys",
    "line_report_apis": "line_report",
    "mobility_scenario_apis": "mobility_scenarios",
    "place_apis": "places",
    "places_nearby_apis": "places_nearby",
    "public_transport_objects_apis": "public_transport_objects",
    "route_schedules_apis": "route_schedules",
    "stop_schedules_apis": "stop_schedules",
    "terminus_schedules_apis": "terminus_schedules",
    "traffic_report_apis": "traffic_reports",
}

FIXED_ARGS: dict[str, Any] = {
    "region_id": "sandbox",
    "lon": 2.37,
    "lat": 48.84,
    "region_lon": 2.35,
    "region_lat": 48.85,
    "resource_path": "lines/line:1",
    "id": "stop_area:1",
    "dataset_id": "dataset:1",
}

# Request fields with no default; every other field keeps its default.
REQUIRED_REQUEST_ARGS: dict[str, dict[str, str]] = {
    "DirectStopPointRequest": {"stop_point_id": "stop_point:1", "line_id": "line:1"},
    "IsochroneRequest": {"from_": "2.37;48.84"},
    "PlaceRequest": {"query": "gare"},
    "PublicTransportObjectRequest": {"query": "gare"},
}


def client_classes(module_name: str) -> tuple[type, type]:
    """Return the (sync, async) client classes of a top-level API module."""
    sync_module = importlib.import_module(f"navitia_client.client.apis.{module_name}")
    async_module = importlib.import_module(
        f"navitia_client.client.aio.apis.{module_name}"
    )
    (sync_cls,) = [
        cls
        for cls in vars(sync_module).values()
        if isinstance(cls, type)
        and issubclass(cls, ApiBaseClient)
        and cls is not ApiBaseClient
    ]
    return sync_cls, getattr(async_module, f"Async{sync_cls.__name__}")


def public_methods(cls: type) -> set[str]:
    return {
        name
        for name, value in vars(cls).items()
        if inspect.isfunction(value) and not name.startswith("_")
    }


def call_arguments(method: Any, use_defaults: bool) -> dict[str, Any]:
    """Fixed arguments by parameter name; the request class built with defaults.

    With use_defaults, parameters that have a default are left out.
    """
    arguments = {}
    for parameter in list(inspect.signature(method).parameters.values())[1:]:
        if use_defaults and parameter.default is not inspect.Parameter.empty:
            continue
        if parameter.name == "request":
            request_cls = parameter.annotation
            arguments["request"] = request_cls(
                **REQUIRED_REQUEST_ARGS.get(request_cls.__name__, {})
            )
        else:
            arguments[parameter.name] = FIXED_ARGS[parameter.name]
    return arguments


def stable_repr(value: Any) -> str:
    # Some parsed entities (Link...) define neither __eq__ nor __repr__.
    return re.sub(r" at 0x[0-9a-f]+", "", repr(value))


def has_defaults(method: Any) -> bool:
    return any(
        parameter.default is not inspect.Parameter.empty
        for parameter in inspect.signature(method).parameters.values()
    )


CASES = [
    (module_name, method_name, use_defaults)
    for module_name in FIXTURES
    for method_name in sorted(public_methods(client_classes(module_name)[0]))
    for use_defaults in (False, True)
    if not use_defaults
    or has_defaults(getattr(client_classes(module_name)[0], method_name))
]


def test_every_top_level_api_module_is_compared() -> None:
    # Given
    aio_apis_dir = Path(inspect.getfile(AsyncApiBaseClient)).parent

    # Then: a new client module must get a fixture here
    modules = {path.stem for path in aio_apis_dir.glob("*_apis.py")}
    assert modules == set(FIXTURES)


@pytest.mark.parametrize("module_name", FIXTURES)
def test_async_client_has_every_public_method_of_the_sync_client(
    module_name: str,
) -> None:
    # Given
    sync_cls, async_cls = client_classes(module_name)

    # Then
    assert issubclass(async_cls, AsyncApiBaseClient)
    assert public_methods(async_cls) == public_methods(sync_cls)
    for name in public_methods(async_cls):
        assert inspect.iscoroutinefunction(getattr(async_cls, name)), name


@pytest.mark.asyncio
@pytest.mark.parametrize(("module_name", "method_name", "use_defaults"), CASES)
async def test_async_method_sends_and_parses_like_the_sync_one(
    module_name: str, method_name: str, use_defaults: bool
) -> None:
    # Given
    sync_cls, async_cls = client_classes(module_name)
    with open(TEST_DATA / f"{FIXTURES[module_name]}.json", encoding="utf-8") as file:
        payload = json.load(file)
    response = MagicMock()
    response.json.return_value = payload
    kwargs = call_arguments(getattr(sync_cls, method_name), use_defaults)

    # When
    with patch.object(
        ApiBaseClient, "get_navitia_api", return_value=response
    ) as sync_get:
        expected = getattr(
            sync_cls("foobar", "https://api.navitia.io/v1/"), method_name
        )(**kwargs)
    with patch.object(
        AsyncApiBaseClient, "get_navitia_api", new=AsyncMock(return_value=response)
    ) as async_get:
        result = await getattr(
            async_cls("foobar", "https://api.navitia.io/v1/"), method_name
        )(**kwargs)

    # Then
    async_get.assert_awaited_once()
    assert async_get.call_args == sync_get.call_args
    assert stable_repr(result) == stable_repr(expected)
