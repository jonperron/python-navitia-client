import json
from datetime import datetime
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import pytest

from navitia_client.client.apis.route_schedules_apis import (
    RouteSchedulesApiClient,
)
from navitia_client.entities.request.route_schedule import RouteScheduleRequest
from navitia_client.entities.response.pt_datetime import PTDatetime
from navitia_client.entities.response.route_schedule import RouteSchedule


@pytest.fixture
def route_schedules_apis():
    return RouteSchedulesApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(RouteSchedulesApiClient, "get_navitia_api")
def test_list_objects_by_region_id_and_path(
    mock_get_navitia_api: MagicMock, route_schedules_apis: RouteSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/route_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    request = RouteScheduleRequest()

    # When
    route_schedules = route_schedules_apis.list_route_schedules_by_region_id_and_path(
        region_id="bar", resource_path="foo:bar:fuzz", request=request
    ).results

    # Then
    assert len(route_schedules) == 1
    assert isinstance(route_schedules[0], RouteSchedule)


@patch.object(RouteSchedulesApiClient, "get_navitia_api")
def test_list_objects_by_coordinates(
    mock_get_navitia_api: MagicMock, route_schedules_apis: RouteSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/route_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    request = RouteScheduleRequest()

    # When
    route_schedules = route_schedules_apis.list_route_schedules_by_coordinates(
        region_lon=1.1, region_lat=1.2, lon=2.1, lat=2.2, request=request
    ).results

    # Then
    assert len(route_schedules) == 1
    assert isinstance(route_schedules[0], RouteSchedule)


@patch.object(RouteSchedulesApiClient, "get_navitia_api")
def test_date_times_are_parsed(
    mock_get_navitia_api: MagicMock, route_schedules_apis: RouteSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/route_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    schedules = route_schedules_apis.list_route_schedules_by_region_id_and_path(
        region_id="sandbox", resource_path="lines/l:1", request=RouteScheduleRequest()
    ).results

    # Then
    date_time = schedules[0].table.rows[0].date_times[0]
    assert date_time.date_time == datetime(2024, 5, 10, 12, 22)
    assert date_time.base_date_time == datetime(2024, 5, 10, 12, 22)
    assert date_time.data_freshness == "base_schedule"


@patch.object(RouteSchedulesApiClient, "get_navitia_api")
def test_items_per_schedule_default_is_not_sent(
    mock_get_navitia_api: MagicMock, route_schedules_apis: RouteSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/route_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response
    request = RouteScheduleRequest()

    # When
    route_schedules_apis.list_route_schedules_by_region_id_and_path(
        region_id="sandbox", resource_path="lines/l:1", request=request
    )

    # Then
    assert "items_per_schedule" not in mock_get_navitia_api.call_args.args[0]


@patch.object(RouteSchedulesApiClient, "get_navitia_api")
def test_items_per_schedule_explicit_value_is_sent(
    mock_get_navitia_api: MagicMock, route_schedules_apis: RouteSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/route_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response
    request = RouteScheduleRequest(items_per_schedule=5)

    # When
    route_schedules_apis.list_route_schedules_by_region_id_and_path(
        region_id="sandbox", resource_path="lines/l:1", request=request
    )

    # Then
    query = parse_qs(urlsplit(mock_get_navitia_api.call_args.args[0]).query)
    assert query["items_per_schedule"] == ["5"]


def test_empty_date_time_is_parsed_as_none() -> None:
    # Given a route schedule cell where the vehicle journey does not stop
    payload = {
        "additional_informations": [],
        "date_time": "",
        "base_date_time": "",
        "links": [],
    }

    # When
    date_time = PTDatetime.from_payload(payload)

    # Then
    assert date_time.date_time is None
    assert date_time.base_date_time is None
    assert date_time.data_freshness is None
