import json
import pytest

from unittest.mock import MagicMock, patch

from navitia_client.entities.response.stop_area import StopArea
from navitia_client.entities.response.code import Code
from navitia_client.entities.request.public_transportations import StopAreaRequest
from navitia_client.client.apis.public_transportation_apis import StopAreaApiClient


@pytest.fixture
def stop_area_apis():
    return StopAreaApiClient(
        auth_token="foobar", base_navitia_url="https://api.navitia.io/v1/"
    )


@patch.object(StopAreaApiClient, "get_navitia_api")
def test_list_entity_collection_from_region(
    mock_get_navitia_api: MagicMock, stop_area_apis: StopAreaApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/stop_areas.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = stop_area_apis.list_entity_collection_from_region(
        "bar", StopAreaRequest()
    )
    physical_modes = response.results

    # Then
    assert len(physical_modes) == 3
    assert isinstance(physical_modes[1], StopArea)


@patch.object(StopAreaApiClient, "get_navitia_api")
def test_get_entity_by_id(
    mock_get_navitia_api: MagicMock, stop_area_apis: StopAreaApiClient
) -> None:
    # Given
    mock_response = MagicMock()
    with open("tests/test_data/stop_areas.json", encoding="utf-8") as file:
        mock_response.json.return_value = json.load(file)

    mock_get_navitia_api.return_value = mock_response

    # When
    response = stop_area_apis.get_entity_by_id("tuz", "1", StopAreaRequest())
    physical_modes = response.results

    # Then
    assert len(physical_modes) == 3
    assert isinstance(physical_modes[0], StopArea)


def test_stop_area_parses_codes() -> None:
    # Given
    with open("tests/test_data/stop_areas.json", encoding="utf-8") as file:
        payload = json.load(file)["stop_areas"][1]

    # When
    stop_area = StopArea.from_payload(payload)

    # Then
    assert stop_area.codes == [
        Code(type="source", value="80153452"),
        Code(type="uic", value="80153452"),
    ]
    assert stop_area.geojson is None
