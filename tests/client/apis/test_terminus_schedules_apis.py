import json
from datetime import datetime
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import pytest

from navitia_client.client.apis.terminus_schedules_apis import (
    TerminusSchedulesApiClient,
)
from navitia_client.entities.request.terminus_schedule import TerminusScheduleRequest
from navitia_client.entities.response.stop_schedule import TerminusSchedule


@pytest.fixture
def terminus_schedules_apis():
    return TerminusSchedulesApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(TerminusSchedulesApiClient, "get_navitia_api")
def test_list_objects_by_region_id_and_path(
    mock_get_navitia_api: MagicMock, terminus_schedules_apis: TerminusSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/terminus_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    request = TerminusScheduleRequest()

    # When
    response = terminus_schedules_apis.list_terminus_schedules_by_region_id_and_path(
        region_id="bar", resource_path="foo:bar:fuzz", request=request
    )
    terminus_schedules = response.results

    # Then
    assert len(terminus_schedules) == 2
    assert isinstance(terminus_schedules[0], TerminusSchedule)


@patch.object(TerminusSchedulesApiClient, "get_navitia_api")
def test_list_objects_by_coordinates(
    mock_get_navitia_api: MagicMock, terminus_schedules_apis: TerminusSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/terminus_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response
    request = TerminusScheduleRequest()

    # When
    response = terminus_schedules_apis.list_terminus_schedules_by_coordinates(
        region_lon=1.1, region_lat=1.2, lon=2.1, lat=2.2, request=request
    )
    terminus_schedules = response.results

    # Then
    assert len(terminus_schedules) == 2
    assert isinstance(terminus_schedules[0], TerminusSchedule)


@patch.object(TerminusSchedulesApiClient, "get_navitia_api")
def test_date_times_are_parsed(
    mock_get_navitia_api: MagicMock, terminus_schedules_apis: TerminusSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/terminus_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response

    # When
    response = terminus_schedules_apis.list_terminus_schedules_by_region_id_and_path(
        region_id="sandbox",
        resource_path="stop_areas/sa:1",
        request=TerminusScheduleRequest(),
    )
    schedules = response.results

    # Then
    date_time = schedules[0].date_times[0]
    assert date_time.date_time == datetime(2024, 5, 19, 13, 8)
    assert date_time.base_date_time == datetime(2024, 5, 19, 13, 8)
    assert date_time.data_freshness == "base_schedule"


@patch.object(TerminusSchedulesApiClient, "get_navitia_api")
def test_items_per_schedule_default_is_not_sent(
    mock_get_navitia_api: MagicMock, terminus_schedules_apis: TerminusSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/terminus_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response
    request = TerminusScheduleRequest()

    # When
    terminus_schedules_apis.list_terminus_schedules_by_region_id_and_path(
        region_id="sandbox", resource_path="stop_areas/sa:1", request=request
    )

    # Then
    assert "items_per_schedule" not in mock_get_navitia_api.call_args.args[0]


@patch.object(TerminusSchedulesApiClient, "get_navitia_api")
def test_items_per_schedule_explicit_value_is_sent(
    mock_get_navitia_api: MagicMock, terminus_schedules_apis: TerminusSchedulesApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/terminus_schedules.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)
    mock_get_navitia_api.return_value = mock_response
    request = TerminusScheduleRequest(items_per_schedule=5)

    # When
    terminus_schedules_apis.list_terminus_schedules_by_region_id_and_path(
        region_id="sandbox", resource_path="stop_areas/sa:1", request=request
    )

    # Then
    query = parse_qs(urlsplit(mock_get_navitia_api.call_args.args[0]).query)
    assert query["items_per_schedule"] == ["5"]
