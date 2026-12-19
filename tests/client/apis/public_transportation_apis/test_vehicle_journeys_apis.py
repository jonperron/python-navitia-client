import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from unittest.mock import MagicMock, patch

from navitia_client.entities.response.vehicle_journey import VehicleJourney
from navitia_client.entities.request.public_transportations import VehicleJourneyRequest
from navitia_client.client.apis.public_transportation_apis import (
    VehicleJourneyApiClient,
)

FIXTURE = Path(__file__).parents[3] / "test_data" / "vehicle_journeys.json"
FIRST_ID = "vehicle_journey:SNCF:2024-04-08:81440:1187:LongDistanceTrain"
SECOND_ID = "vehicle_journey:SNCF:2024-04-08:81441:1187:LongDistanceTrain"
URL = "https://api.navitia.io/v1/coverage/tuz/vehicle_journeys"
QUERY = "?start_page=0&count=10&depth=1&disable_geojson=False&distance=200"


def load_fixture() -> dict[str, Any]:
    with open(FIXTURE, encoding="utf-8") as file:
        return json.load(file)


@pytest.fixture
def vehicle_journeys_apis():
    return VehicleJourneyApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(VehicleJourneyApiClient, "get_navitia_api")
def test_list_entity_collection_from_region(
    mock_get_navitia_api: MagicMock, vehicle_journeys_apis: VehicleJourneyApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    mock_response.json.return_value = load_fixture()
    mock_get_navitia_api.return_value = mock_response

    # When
    response = vehicle_journeys_apis.list_entity_collection_from_region(
        "tuz", VehicleJourneyRequest()
    )

    # Then
    mock_get_navitia_api.assert_called_once_with(URL + QUERY)
    assert [vj.id for vj in response.results] == [FIRST_ID, SECOND_ID]
    assert response.pagination is not None
    assert response.pagination.total_result == 2


@patch.object(VehicleJourneyApiClient, "get_navitia_api")
def test_get_entity_by_id(
    mock_get_navitia_api: MagicMock, vehicle_journeys_apis: VehicleJourneyApiClient
) -> None:
    # Given
    payload = load_fixture()
    payload["vehicle_journeys"] = payload["vehicle_journeys"][:1]
    mock_response = MagicMock()
    mock_response.json.return_value = payload
    mock_get_navitia_api.return_value = mock_response

    # When
    response = vehicle_journeys_apis.get_entity_by_id(
        "tuz", FIRST_ID, VehicleJourneyRequest()
    )

    # Then
    mock_get_navitia_api.assert_called_once_with(f"{URL}/{FIRST_ID}{QUERY}")
    assert [vj.id for vj in response.results] == [FIRST_ID]


def test_vehicle_journey_parses_fixture() -> None:
    # Given
    payload = load_fixture()["vehicle_journeys"][0]

    # When
    vj = VehicleJourney.from_payload(payload)

    # Then
    assert vj.id == FIRST_ID
    assert vj.name == "81440"
    assert vj.headsign == "81440"
    assert [(code.type, code.value) for code in vj.codes] == [
        ("rt_piv", "2024-04-08:81440:1187:rail:international:FERRE"),
        ("source", "c1a8e28b6c3960f4a3e116d4f16ad62c"),
    ]
    assert [d.id for d in vj.disruptions] == ["17283fae-7dcf-11e8-898e-005056a47b86"]
    assert vj.journey_pattern is not None
    assert vj.journey_pattern.id == "journey_pattern:0"
    assert vj.trip is not None
    assert vj.trip.id == "SNCF:2024-04-08:81440:1187:LongDistanceTrain"
    assert vj.calendars is not None
    assert vj.calendars[0].active_periods[0].begin == datetime(2024, 4, 8)
    assert vj.calendars[0].week_pattern.monday is True
    assert vj.calendars[0].week_pattern.tuesday is False
    assert vj.validity_pattern is not None
    assert vj.validity_pattern.beginning_date == datetime(2024, 4, 6)
    assert vj.stop_times is not None
    assert len(vj.stop_times) == 6
    first, second = vj.stop_times[0], vj.stop_times[1]
    assert first.stop_point.id == "stop_point:SNCF:87212464:LongDistanceTrain"
    assert first.stop_point.name == "Lauterbourg"
    assert (first.arrival_time, first.departure_time) == ("045500", "045500")
    assert (first.utc_arrival_time, first.utc_departure_time) == ("025500", "025500")
    assert (first.pickup_allowed, first.drop_off_allowed) == (True, False)
    assert (second.arrival_time, second.departure_time) == ("045800", "045830")
    assert second.skipped_stop is False
