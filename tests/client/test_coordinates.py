"""Coordinates that go into a URL path are checked before any HTTP call.

Every public method taking lon/lat (or region_lon/region_lat), sync and
async, rejects non-numeric, non-finite or out-of-range values with a
ValueError, and keeps the caller's own spelling of valid values in the URL.
"""

import asyncio
import inspect
from decimal import Decimal
from fractions import Fraction
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from navitia_client import AsyncNavitiaClient, NavitiaClient

COORDINATES = ("lon", "lat", "region_lon", "region_lat")
OTHER_ARGS = {
    "region_id": "sandbox",
    "object_id": "line:1",
    "id": "stop_area:1",
    "resource_path": "lines/line:1",
}


# One instance per facade: building the HTTP clients dominates the run time.
FACADES = {
    facade: facade(auth_token="foobar")
    for facade in (NavitiaClient, AsyncNavitiaClient)
}


def _coordinate_methods() -> list[tuple[Any, str, str]]:
    """Every (facade, client, method) taking coordinates, sync and async."""
    cases = []
    for facade, client in FACADES.items():
        for client_name, prop in vars(facade).items():
            if not isinstance(prop, property) or client_name == "raw":
                continue
            for method_name, method in inspect.getmembers(
                type(getattr(client, client_name)), inspect.isfunction
            ):
                params = inspect.signature(method).parameters
                if not method_name.startswith("_") and set(COORDINATES) & set(params):
                    cases.append((facade, client_name, method_name))
    return cases


METHODS = _coordinate_methods()
IDS = [f"{facade.__name__}.{client}.{method}" for facade, client, method in METHODS]


def _call(
    facade: Any, client_name: str, method_name: str, coordinates: dict[str, Any]
) -> MagicMock:
    """Call the method with get_navitia_api mocked to fail; return the mock."""
    client = getattr(FACADES[facade], client_name)
    method = getattr(client, method_name)
    kwargs: dict[str, Any] = {}
    for name in inspect.signature(method).parameters:
        if name in COORDINATES:
            kwargs[name] = coordinates[name]
        elif name in OTHER_ARGS:
            kwargs[name] = OTHER_ARGS[name]
        elif name == "request":
            kwargs[name] = MagicMock(**{"to_filters.return_value": {}})
    is_async = inspect.iscoroutinefunction(method)
    with patch.object(
        type(client),
        "get_navitia_api",
        new_callable=AsyncMock if is_async else MagicMock,
        side_effect=RuntimeError,
    ) as mock_get_navitia_api:
        try:
            result = method(**kwargs)
            if is_async:
                asyncio.run(result)
        except RuntimeError:
            pass
    return mock_get_navitia_api


VALID = {"lon": 2.37, "lat": 48.84, "region_lon": 2.35, "region_lat": 48.85}
BAD_ANY = [
    "2/../x",
    "nan",
    float("nan"),
    float("inf"),
    None,
    "abc",
    "2;3",
    " 2",
    "2\n",
    True,
    b"2",
    Fraction(1, 2),  # str() is "1/2"
    10**400,  # float() raises OverflowError
    "1_0",
    "1e" + "9" * 30,  # Decimal() raises InvalidOperation
    "\u0662",  # Arabic-Indic digit two
]
BAD_RANGE = {
    "lon": [181, -180.5, Decimal("180.0000000000000000001")],
    "lat": [91, -91, Decimal("-90.0000000000000000001")],
}


@pytest.mark.parametrize("facade, client_name, method_name", METHODS, ids=IDS)
@pytest.mark.parametrize("bad", BAD_ANY + ["range"], ids=lambda bad: repr(bad)[:20])
def test_bad_coordinate_raises_before_any_http_call(
    facade: Any, client_name: str, method_name: str, bad: Any
) -> None:
    for name in COORDINATES:
        method = getattr(getattr(FACADES[facade], client_name), method_name)
        if name not in inspect.signature(method).parameters:
            continue
        values = BAD_RANGE[name.removeprefix("region_")] if bad == "range" else [bad]
        for value in values:
            # Given: one bad coordinate, the others valid
            coordinates = {**VALID, name: value}

            # When / Then: without the check, the mocked HTTP call is reached
            # and assert_not_called fails instead of a ValueError
            with pytest.raises(ValueError, match="itude"):
                mock_get_navitia_api = _call(
                    facade, client_name, method_name, coordinates
                )
                mock_get_navitia_api.assert_not_called()


@pytest.mark.parametrize("facade, client_name, method_name", METHODS, ids=IDS)
@pytest.mark.parametrize(
    "lon, lat",
    [
        (2, 48),
        (2.37, 48.84),
        ("2.370", "48.84"),
        (-180, -90),
        (180, 90),
        (-91, 0),
        (Decimal("2.5"), 1e-05),
    ],
)
def test_valid_coordinates_keep_the_caller_spelling(
    facade: Any, client_name: str, method_name: str, lon: Any, lat: Any
) -> None:
    # Given: region and point differ, so a swapped pair shows
    coordinates = {"lon": lon, "lat": lat, "region_lon": "2.35", "region_lat": "48.85"}

    # When
    mock_get_navitia_api = _call(facade, client_name, method_name, coordinates)

    # Then: access points have always sent float() values; the rest sends
    # what the caller gave
    mock_get_navitia_api.assert_called_once()
    url = mock_get_navitia_api.call_args.args[0] + "/"
    method = getattr(getattr(FACADES[facade], client_name), method_name)
    params = inspect.signature(method).parameters
    if client_name == "access_points":
        lon, lat = float(lon), float(lat)
    if "region_lon" in params:
        assert "/coverage/2.35;48.85/" in url
    if "lon" in params:
        assert f"/{lon};{lat}/" in url
