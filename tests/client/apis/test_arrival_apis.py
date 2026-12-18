import json
from unittest.mock import MagicMock, patch

import pytest

from navitia_client.client.apis.arrival_apis import (
    ArrivalApiClient,
)
from navitia_client.entities.request.arrival import ArrivalRequest
from navitia_client.entities.response.arrival import Arrival
from navitia_client.entities.response.display_information import DisplayInformation


@pytest.fixture
def arrival_apis():
    return ArrivalApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(ArrivalApiClient, "get_navitia_api")
def test_list_objects_by_id_and_path(
    mock_get_navitia_api: MagicMock, arrival_apis: ArrivalApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/arrivals.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = ArrivalRequest()
    response = arrival_apis.list_arrivals_by_region_id_and_path(
        region_id="bar", resource_path="foo:bar:fuzz", request=request
    )
    arrivals = response.results

    # Then
    assert len(arrivals) == 10
    assert isinstance(arrivals[0], Arrival)


@patch.object(ArrivalApiClient, "get_navitia_api")
def test_list_objects_by_coordinates(
    mock_get_navitia_api: MagicMock, arrival_apis: ArrivalApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/arrivals.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    request = ArrivalRequest()
    response = arrival_apis.list_arrivals_by_coordinates(
        region_lon=1.1, region_lat=2.2, lat=1.3, lon=2.3, request=request
    )
    arrivals = response.results

    # Then
    assert len(arrivals) == 10
    assert isinstance(arrivals[0], Arrival)


def test_arrival_parses_display_informations_and_optional_stop_date_time_keys() -> None:
    with open("tests/test_data/arrivals.json", encoding="utf-8") as file:
        payload = json.load(file)["arrivals"][0]

    parsed = Arrival.from_payload(payload)

    assert isinstance(parsed.display_informations, DisplayInformation)
    assert parsed.display_informations.name == payload["display_informations"]["name"]
    assert parsed.stop_date_time.links is not None

    del payload["display_informations"]
    del payload["stop_date_time"]["links"]
    del payload["stop_date_time"]["additional_informations"]
    parsed = Arrival.from_payload(payload)

    assert parsed.display_informations is None
    assert parsed.stop_date_time.links is None
    assert parsed.stop_date_time.additional_informations is None
