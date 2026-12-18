import json
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.isochrone_apis import IsochronesApiClient
from navitia_client.entities.request.isochrone import IsochroneRequest
from navitia_client.entities.response.isochrones import Isochrone


@pytest.fixture
def isochrones_apis():
    return IsochronesApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(IsochronesApiClient, "get_navitia_api")
def test_list_covered_areas_with_region_id(
    mock_get_navitia_api: MagicMock, isochrones_apis: IsochronesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/isochrones.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = IsochroneRequest(from_="foo")
    isocrhones = isochrones_apis.list_isochrones_with_region_id(
        region_id="bar", request=request
    ).results

    # Then
    assert len(isocrhones) == 1
    assert isinstance(isocrhones[0], Isochrone)


@patch.object(IsochronesApiClient, "get_navitia_api")
def test_list_covered_areas(
    mock_get_navitia_api: MagicMock, isochrones_apis: IsochronesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/isochrones.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = IsochroneRequest(from_="foo")
    isocrhones = isochrones_apis.list_isochrones(request=request).results

    # Then
    assert len(isocrhones) == 1
    assert isinstance(isocrhones[0], Isochrone)


def test_isochrone_request_positional_from_still_works() -> None:
    assert IsochroneRequest("foo").to_filters()["from"] == "foo"


def test_isochrone_request_needs_from_or_to() -> None:
    with pytest.raises(ValueError, match="needs 'from_' or 'to'"):
        IsochroneRequest()


def test_isochrone_request_rejects_both_from_and_to() -> None:
    with pytest.raises(ValueError, match="not both"):
        IsochroneRequest(from_="foo", to="bar")


def test_isochrone_request_rechecks_both_set_when_building_filters() -> None:
    request = IsochroneRequest(from_="foo")
    request.to = "bar"
    with pytest.raises(ValueError, match="not both"):
        request.to_filters()


def test_isochrone_request_accepts_only_from_or_only_to() -> None:
    from_filters = IsochroneRequest(from_="foo").to_filters()
    to_filters = IsochroneRequest(to="bar").to_filters()
    assert from_filters["from"] == "foo" and "to" not in from_filters
    assert to_filters["to"] == "bar" and "from" not in to_filters


def test_isochrone_parses_minimal_payload_with_to() -> None:
    # Given: the doc example carries only geojson; arrival-before gives `to`
    payload = {
        "geojson": {"type": "MultiPolygon", "coordinates": []},
        "to": {"id": "stop_area:A", "name": "A", "embedded_type": "stop_area"},
    }

    # When
    isochrone = Isochrone.from_payload(payload)

    # Then
    assert isochrone.geojson == {"type": "MultiPolygon", "coordinates": []}
    assert isochrone.from_ is None
    assert isochrone.to is not None and isochrone.to.id == "stop_area:A"
    assert isochrone.max_date_time is None
    assert isochrone.min_date_time is None
    assert isochrone.requested_date_time is None
    assert isochrone.max_duration is None
    assert isochrone.min_duration is None


def test_isochrone_parses_full_fixture() -> None:
    with open("tests/test_data/isochrones.json", encoding="utf-8") as file:
        payload = json.load(file)["isochrones"][0]

    isochrone = Isochrone.from_payload(payload)

    assert isochrone.from_ is not None
    assert isochrone.to is None
    assert isochrone.max_duration == 120
    assert isochrone.min_duration == 0
    assert isochrone.max_date_time == datetime(2024, 5, 23, 9, 43, 55)


def test_isochrone_request_rechecks_from_or_to_when_building_filters() -> None:
    request = IsochroneRequest(from_="foo")
    request.from_ = None
    with pytest.raises(ValueError, match="needs 'from_' or 'to'"):
        request.to_filters()


def test_isochrone_payload_without_geojson_raises() -> None:
    with pytest.raises(KeyError, match="geojson"):
        Isochrone.from_payload({"max_duration": 60})
